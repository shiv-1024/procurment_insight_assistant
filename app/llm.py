
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq


BASE_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BASE_DIR / ".env"

load_dotenv(ENV_FILE, override=True)


class GroqLLM:

    def __init__(self):

        self.model_name = os.getenv(
            "GROQ_MODEL",
            "openai/gpt-oss-120b"
        )

        api_key = os.getenv("GROQ_API_KEY")

        if not api_key:
            raise ValueError(
                f"GROQ_API_KEY not found. Check {ENV_FILE}"
            )

        self.client = Groq(api_key=api_key)

        print("Groq client initialized successfully")

    def generate_answer(self, query: str, retrieved_docs: list):

        if not retrieved_docs:
            return (
                "I couldn't find relevant supplier information "
                "to answer this question."
            )

        context = ""

        for doc in retrieved_docs:

            metadata = doc["metadata"]

            context += f"""
Supplier ID: {doc['id']}
Supplier Name: {metadata.get('supplier_name')}
Category: {metadata.get('category')}
Region: {metadata.get('region')}
Risk Score: {metadata.get('risk_score')}
Price Index: {metadata.get('price_index')}
Contract End Date: {metadata.get('contract_end_date')}
Supplier Information: {doc['content']}
---
"""

        system_prompt = """
You are a procurement data analysis assistant.

Answer questions using ONLY the supplier information provided
in the context.

Instructions:
1. Do not invent supplier information or numerical values.
2. Cite the Supplier ID for every supplier you mention.
3. If the context does not contain enough information,
   clearly say so.
4. Distinguish missing information from negative findings.
5. Do not claim historical pricing trends because the dataset
   contains only a single price index snapshot per supplier.
6. Keep answers clear, accurate and concise.
7. Do not claim that retrieved records represent the entire
   dataset unless the context establishes that.
"""

        user_prompt = f"""
Supplier Context:
{context}

User Question:
{query}

Provide a grounded answer with supplier ID citations.
"""

        response = self.client.chat.completions.create(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": user_prompt
                }
            ],
            temperature=0.1
        )

        return response.choices[0].message.content
