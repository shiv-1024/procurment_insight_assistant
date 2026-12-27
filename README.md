# Procurement Insight Assistant

A Retrieval-Augmented Generation (RAG) application that answers natural-language questions about supplier information using a CSV dataset. It combines semantic search, vector storage, and Large Language Model (LLM) generation to provide contextual answers with supplier citations.

## 1. Project Overview

The Procurement Insight Assistant helps users explore supplier information, identify potential risks, and retrieve contract-related details through natural-language questions.

The application uses a RAG architecture to retrieve relevant supplier records from a CSV-based knowledge source and generate answers using an LLM.

### Key Features

- Load supplier information from a CSV dataset.
- Generate text embeddings using Sentence Transformers.
- Store and retrieve supplier records using ChromaDB.
- Answer natural-language questions through a REST API.
- Generate contextual responses using the Groq LLM API.
- Return supplier IDs and names as citations.
- Handle questions about contracts expiring within the next six months using exact date filtering.
- Report suppliers with missing contract dates separately.

## 2. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| API Framework | FastAPI |
| Data Processing | Pandas |
| Embedding Model | all-MiniLM-L6-v2 |
| Vector Database | ChromaDB |
| LLM Provider | Groq |
| LLM Model | openai/gpt-oss-120b |
| API Testing | Swagger UI |
| Sample Q&A Generation | Python Requests |

### Why These Technologies?

**FastAPI:** Used to create REST API endpoints and provide interactive API documentation.

**Sentence Transformers:** The `all-MiniLM-L6-v2` model generates 384-dimensional embeddings for semantic representation and similarity-based retrieval.

**ChromaDB:** Used as a persistent vector database to store supplier documents, embeddings, and metadata.

**Groq:** Provides LLM inference through an API. The selected model is used to generate natural-language answers from retrieved supplier context.

**Pandas:** Used for loading and processing supplier records, including exact contract-date filtering.

## 3. Project Structure

```text
candidate_assignment/
│
├── .venv/
│
├── app/
│   ├── __pycache__/
│   ├── chromadb/
│   ├── database.py
│   ├── embedding.py
│   ├── ingestion.py
│   ├── llm.py
│   ├── main.py
│   ├── notebook.ipynb
│   ├── retrieval.py
│
├── chromadb/
├── data/
│   └── suppliers.csv
├── data/
│   └── run_sample.py
├── .env
├── AI_Intern_Assignment_Candidate.md
├── requirements.txt
├── README.md
└── sample_qa.md
```

The ChromaDB directories are used for persistent vector storage. The configured `persist_directory` in `database.py` determines which directory is active.

## 4. Installation and Setup

### Prerequisites

- Python 3.10 or later, compatible with the installed dependencies.
- A Groq API key.
- Git (optional).

### Step 1: Clone the Repository

```bash
git clone <procurment_insight_assistant>
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the environment on Windows:

```bash
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure Environment Variables

Create a `.env` file in the project root.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Replace the placeholder with your actual Groq API key.

**Security:** Never commit your `.env` file or expose your API key in the repository.

## 5. Running the Application

Run the following command from the project root:

```bash
uvicorn app.main:app --reload
```

The application will start at:

```text
http://127.0.0.1:8000
```

During startup, the application:

1. Loads the supplier CSV dataset.
2. Generates document embeddings.
3. Stores supplier records in ChromaDB.
4. Initializes the retrieval and LLM components.

### API Documentation

FastAPI provides interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

## 6. API Usage

### Endpoint

`POST /ask`

### Request Example

```json
{
  "question": "Which suppliers have the highest risk scores?"
}
```

### Response Structure

```json
{
  "question": "Which suppliers have the highest risk scores?",
  "answer": "Generated answer based on retrieved supplier information.",
  "citations": [
    {
      "supplier_id": "SUP-001",
      "supplier_name": "Northwind Components"
    }
  ]
}
```

The response contains the original question, generated answer, and supplier citations.

### cURL Example

```bash
curl -X POST "http://127.0.0.1:8000/ask" \
-H "Content-Type: application/json" \
-d "{\"question\":\"Which suppliers have the highest risk scores?\"}"
```

## 7. System Architecture

The application follows a Retrieval-Augmented Generation architecture.

```text
             Supplier CSV
                  |
                  v
             Data Ingestion
                  |
                  v
           Document Creation
                  |
                  v
         Sentence Transformer
             (Embeddings)
                  |
                  v
             ChromaDB
            (Vector Store)
                  |
                  |
User Question    |
      |           |
      v           |
Query Embedding   |
      |           |
      v           |
Similarity Retrieval
      |
      v
Relevant Supplier Records
      |
      v
   Context + Query
      |
      v
     Groq LLM
      |
      v
Generated Answer + Citations
      |
      v
    FastAPI Response
```

### Processing Workflow

1. **Data Ingestion:** Loads supplier records from the CSV dataset.
2. **Document Creation:** Converts each supplier record into a structured text document with metadata.
3. **Embedding Generation:** Uses `all-MiniLM-L6-v2` to generate numerical vector representations.
4. **Vector Storage:** Stores embeddings, documents, IDs, and metadata in ChromaDB.
5. **Query Processing:** Converts the user's question into an embedding.
6. **Retrieval:** Retrieves relevant supplier records using vector similarity.
7. **LLM Generation:** Sends the question and retrieved context to Groq.
8. **Response Generation:** Returns the generated answer and supplier citations through FastAPI.

For supported six-month contract-expiry questions, the application uses direct Pandas date filtering rather than relying on semantic similarity alone.

## 8. Handling Ambiguous Time-Range Questions

The supplier dataset contains contract end dates, but users may ask questions using relative time expressions such as "in the next six months."

To handle this ambiguity consistently, the following policy is implemented for supported six-month queries:

1. **Reference Date:** The current date when the question is processed is used as the reference date.
2. **Time-Range Interpretation:** "Next six months" is interpreted as six calendar months from the reference date, rather than a fixed period of 180 days.
3. **Date Filtering:** Suppliers with contract end dates between the reference date and the calculated six-month boundary, inclusive, are included.
4. **Expired Contracts:** Contracts with dates earlier than the reference date are excluded from upcoming contract results.
5. **Missing Contract Dates:** Suppliers with unavailable contract end dates are reported separately. Their dates are not estimated or assumed.
6. **Data Limitations:** Results are based only on the supplied CSV dataset.

**Example:**

If the question is asked on 27 December 2026, the next six months are interpreted as 27 December 2026 through 27 June 2027.

The application uses Pandas to perform exact date comparisons and returns supplier IDs and names as citations.

## 9. Sample Questions and Answers

The project includes `sample_qa.md`, containing sample questions, actual API-generated responses, and supplier citations.

Example questions include:

1. Which suppliers have the highest risk scores?
2. Which suppliers belong to the APAC region?
3. Which suppliers belong to the Electronics category?
4. Which suppliers have missing contract end dates?
5. Which suppliers have contracts expiring in the next six months?
6. Which suppliers have delivery-related risks mentioned in their notes?
7. Are there any suppliers with high risk scores in the EMEA region?
8. What are the historical pricing trends of the suppliers?

### Generate Sample Q&A

Start the FastAPI application in one terminal:

```bash
uvicorn app.main:app --reload
```

Open another terminal and run:

```bash
python app/run_sample_qa.py
```

The script sends sample questions to the API and saves the actual responses and citations in `sample_qa.md`.

## 10. Limitations and Future Improvements

The current implementation can be improved in several areas:

- Introduce hybrid retrieval combining semantic similarity with structured filtering for exact numerical and categorical queries.
- Improve unsupported-question handling and responses when retrieved information is insufficient.
- Add automated tests comparing API results against the original CSV dataset.
- Evaluate retrieval precision, recall, answer faithfulness, and citation accuracy.
- Support more flexible date expressions, including three-month periods, quarters, and custom date ranges.
- Incorporate historical supplier data to support pricing trend analysis.

The current dataset contains only one price index snapshot per supplier, so historical pricing trends cannot be established from the available records.

## 11. AI Tools Used and Disclosure

**AI Tool: ChatGPT (OpenAI)**

ChatGPT was used as an AI-assisted development tool throughout the project.

The following activities were supported:

- **Debugging:** Assistance in identifying and resolving implementation issues involving Python imports, environment configuration, ChromaDB integration, and Groq API errors.
- **Documentation:** Assistance in preparing project documentation, architecture explanations, and API usage examples.

## 12. Conclusion

The Procurement Insight Assistant demonstrates the use of Retrieval-Augmented Generation to build a natural-language supplier information assistant.

By combining semantic embeddings, persistent vector storage, LLM-based answer generation, exact contract-date filtering, and FastAPI, the application provides an interface for exploring supplier information while returning source citations.

The project demonstrates practical integration of data processing, vector databases, language models, and REST API development.
