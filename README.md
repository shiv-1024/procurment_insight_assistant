# Procurement Insight Assistant

A Retrieval-Augmented Generation (RAG) application that answers natural-language questions about supplier information using a CSV dataset. The application retrieves relevant supplier records from a ChromaDB vector database and uses a Large Language Model (LLM) to generate grounded answers with supplier citations.

## 1. Project Overview

The Procurement Insight Assistant helps users understand supplier information, identify potential risks, compare suppliers, and retrieve contract-related details through natural-language questions.

The application uses a RAG architecture to ensure that answers are based on the available supplier records rather than relying entirely on the LLM's pretrained knowledge.

### Key Features

- Load and process supplier records from CSV.
- Generate embeddings using Sentence Transformers.
- Store and retrieve supplier records using ChromaDB.
- Search supplier information through natural-language queries.
- Generate contextual answers using the Groq LLM API.
- Include supplier IDs and names as citations.
- Handle missing information and unsupported questions without inventing supplier facts.
- Expose functionality through a FastAPI REST API.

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
| API Testing | Swagger UI / Postman / Python Requests |

### Why These Technologies?

- **FastAPI:** Provides a lightweight REST API with automatic interactive documentation.
- **Sentence Transformers:** Generates semantic embeddings for supplier records and user queries.
- **ChromaDB:** Provides persistent vector storage and similarity-based retrieval.
- **Groq:** Provides LLM inference through an API.
- **Pandas:** Handles CSV loading, data cleaning, and structured data processing.

## 3. Project Structure

```text
candidate_assignment/
│
├── app/
│   ├── database.py
│   ├── embedding.py
│   ├── ingestion.py
│   ├── llm.py
│   ├── main.py
│   └── retrieval.py
│
├── data/
│   └── suppliers.csv
│
├── notebooks/
│   └── procurement_rag.ipynb
│
├── chroma_db/
│
├── tests/
│   └── test_api.py
│
├── architecture/
│   └── architecture.md
│
├── .env
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The ChromaDB directory is generated when the application creates or accesses its persistent vector store.

## 4. Installation and Setup

### Prerequisites

- Python 3.10 or later (use a Python version compatible with the installed dependencies).
- A Groq API key.
- Git (optional).

### Step 1: Clone the Repository

```bash
git clone rag_project
cd candidate_assignment
```

### Step 2: Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

On Linux or macOS:

```bash
source .venv/bin/activate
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

From the project root, run:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

### API Documentation

FastAPI provides interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Health check:

```text
http://127.0.0.1:8000/health
```

The application loads the supplier dataset, generates embeddings, and stores the supplier records in ChromaDB during startup.

## 6. API Usage

### Endpoint

`POST /ask`

### Request

```json
{
  "question": "Which suppliers have the highest risk scores?"
}
```

### Example Response

```json
{
  "question": "Which suppliers have the highest risk scores?",
  "answer": "The following suppliers have high risk scores based on the available records: ...",
  "citations": [
    {
      "supplier_id": "SUP-001",
      "supplier_name": "Northwind Components"
    }
  ]
}
```

*The response above illustrates the API structure. Actual answers and citations depend on the retrieved records.*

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
       ChromaDB Store
               |
               |
User Question  |
      |        |
      v        |
Query Embedding
      |
      v
Similarity Retrieval
      |
      v
Relevant Supplier Records
      |
      v
   Context + Question
      |
      v
       Groq LLM
      |
      v
 Grounded Answer + Citations
      |
      v
     FastAPI Response
```

### Workflow

1. **Data ingestion:** Loads supplier records from the CSV dataset.
2. **Document creation:** Converts each supplier record into a structured text document with metadata.
3. **Embedding generation:** Uses `all-MiniLM-L6-v2` to convert supplier documents into numerical vectors.
4. **Vector storage:** Stores document embeddings, IDs, and metadata in ChromaDB.
5. **Query processing:** Converts the user's question into an embedding.
6. **Retrieval:** Retrieves relevant supplier records using vector similarity.
7. **LLM generation:** Sends the question and retrieved context to Groq.
8. **Response:** Returns a natural-language answer with supplier citations through FastAPI.

## 8. Current Implementation and Limitations

The current implementation uses semantic similarity retrieval to identify relevant supplier records from ChromaDB. The retrieved context is passed to the Groq LLM to generate a natural-language response.

### Current Limitations

- Retrieval is based on semantic similarity and may not always return every record matching an exact numerical or categorical condition.
- The system's ability to reject unsupported questions requires further validation.
- Historical pricing trends cannot be determined because the dataset contains only one price index snapshot per supplier.
- Missing contract dates are represented as unavailable rather than inferred.
- Retrieval accuracy and answer faithfulness have not yet been evaluated through a complete automated test suite.

## 9. Running Manual API Tests

The API can be tested using Swagger UI or Postman.

Start the application:

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

Use the `POST /ask` endpoint and provide questions about supplier records.

Example questions:

1. Which suppliers belong to the APAC region?
2. Which suppliers have the highest risk scores?
3. Which suppliers belong to the Electronics category?
4. Which suppliers have missing contract end dates?
5. Which suppliers have delivery-related risks mentioned in their notes?

## 10. Future Improvements

- Implement structured filtering for exact supplier attributes and numerical conditions.
- Introduce hybrid retrieval combining semantic similarity and structured filtering.
- Improve handling of unsupported questions and insufficient retrieval results.
- Add automated tests comparing API results against the original CSV dataset.
- Evaluate retrieval precision, recall, answer faithfulness, and citation accuracy.
- Improve contract-date query handling and ambiguity resolution.

AI Tool: ChatGPT (OpenAI)

ChatGPT was used as an AI-assisted development tool throughout the project.

The following activities were supported by ChatGPT:

Debugging: Help identifying and resolving implementation issues, including Python imports, environment variable configuration, API integration, and runtime errors.

Documentation: Assistance in preparing the README, architecture explanation, and API usage examples.

## 12. Conclusion

The Procurement Insight Assistant demonstrates how Retrieval-Augmented Generation can be used to build a supplier information assistant.

By combining semantic embeddings, persistent vector storage, LLM-based answer generation, and a REST API, the application provides a natural-language interface to structured supplier data while emphasizing grounded responses and source citations.
