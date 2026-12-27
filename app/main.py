import pandas as pd
import re
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .database import VectorStore
from .retrieval import RagRetriever
from .embedding import Embedding_Manager
from .llm import GroqLLM
from .ingestion import load_suppliers, convert_to_documents

app = FastAPI(
    title="Procurement Insight Assistant",
    description="A RAG-powered assistant for supplier data analysis.",
    version="1.0.0"
)


class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="Natural-language question about suppliers"
    )


class Citation(BaseModel):
    supplier_id: str
    supplier_name: str


class AnswerResponse(BaseModel):
    question: str
    answer: str
    citations: list[Citation]


class ProcurementAssistant:

    def __init__(self):

        self.embedding_manager = Embedding_Manager()
        self.vector_store = VectorStore()

        self.retriever = RagRetriever(
            database=self.vector_store,
            embedding_manager=self.embedding_manager
        )

        self.llm = GroqLLM()

    def ingest(self):
        df = load_suppliers("data/suppliers.csv")

        self.df = df  # Keep original records for exact filtering

        ids, documents, metadatas = convert_to_documents(df)
        embeddings = self.embedding_manager.generate_embedding(documents)

        self.vector_store.add_documents(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas
        )

        print(f"Successfully ingested {len(documents)} suppliers")


    def ask(self, query: str):

        six_month_pattern = (
            r"next\s+(six|6)\s+months|"
            r"coming\s+(six|6)\s+months|"
            r"within\s+(six|6)\s+months"
        )

        if re.search(six_month_pattern, query.lower()):


            start_date = pd.Timestamp.now().normalize()


            end_date = start_date + pd.DateOffset(months=6)


            contract_dates = pd.to_datetime(
                self.df["contract_end_date"],
                errors="coerce"
            )

            upcoming = self.df[
                (contract_dates >= start_date) &
                (contract_dates <= end_date)
            ].copy()


            missing = self.df[
                contract_dates.isna()
            ].copy()

            answer = (
                f"Contract expiry period: "
                f"{start_date.strftime('%d %B %Y')} to "
                f"{end_date.strftime('%d %B %Y')}.\n\n"
            )

            if not upcoming.empty:
                answer += "Suppliers with contracts expiring in this period:\n"

                for index, row in upcoming.iterrows():
                    supplier_id = f"SUP-{index + 1:03d}"

                    answer += (
                        f"- {row['supplier_name']} "
                        f"({supplier_id}) - "
                        f"{contract_dates.loc[index].strftime('%d %B %Y')}\n"
                    )
            else:
                answer += "No suppliers with contract end dates were found in this period.\n"

            if not missing.empty:
                answer += "\nSuppliers with unavailable contract end dates:\n"

                for index, row in missing.iterrows():
                    supplier_id = f"SUP-{index + 1:03d}"

                    answer += (
                        f"- {row['supplier_name']} ({supplier_id})\n"
                    )

            answer += (
                "\nNote: Missing contract dates are not estimated. "
                "Results are based on the supplied CSV dataset."
            )


            relevant_records = pd.concat([upcoming, missing])

            citations = [
                {
                    "supplier_id": f"SUP-{index + 1:03d}",
                    "supplier_name": row["supplier_name"]
                }
                for index, row in relevant_records.iterrows()
            ]

            return {
                "question": query,
                "answer": answer,
                "citations": citations
            }

        retrieved_docs = self.retriever.retrieve(
            query=query,
            top_k=10
        )

        answer = self.llm.generate_answer(
            query=query,
            retrieved_docs=retrieved_docs
        )

        citations = [
            {
                "supplier_id": doc["id"],
                "supplier_name": doc["metadata"]["supplier_name"]
            }
            for doc in retrieved_docs
        ]

        return {
            "question": query,
            "answer": answer,
            "citations": citations
        }



assistant = None


@app.on_event("startup")
def startup_event():

    global assistant

    assistant = ProcurementAssistant()
    assistant.ingest()


@app.get("/health")
def health_check():

    return {
        "status": "healthy",
        "application": "Procurement Insight Assistant"
    }


@app.post("/ask", response_model=AnswerResponse)
def ask_question(request: QuestionRequest):

    if assistant is None:
        raise HTTPException(
            status_code=503,
            detail="Assistant is not initialized"
        )

    try:
        result = assistant.ask(request.question)
        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )
