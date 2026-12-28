# DocuMind AI

DocuMind AI is a document question-answering app focused on the European Union AI Act. It combines a React chat interface with a FastAPI service that retrieves relevant passages from indexed PDFs and uses Google's Gemini API to answer questions grounded in those passages.

## Features

- Ask questions about the pre-indexed EU AI Act or uploaded PDF documents.
- Upload PDF files through the API (up to 20 MB each) and index them for retrieval.
- Search with both semantic vector similarity and BM25 keyword matching, then rerank candidate passages.
- View source passages and page numbers alongside answers.
- Choose a document in the web interface or search across the available corpus.

The chat interface does not currently include a PDF upload control; upload documents through the API endpoint described below.

## How it works

1. The API loads the FAISS index and its metadata from `storage/vector_store/` at startup.
2. PDF uploads are saved under `storage/uploads/`, parsed into text chunks, embedded with Gemini, and added to the FAISS index. The updated index and metadata are saved to disk.
3. For a question, the service creates a query embedding, gathers semantic and keyword matches, and reranks them with a CrossEncoder.
4. Gemini generates a concise answer using the retrieved passages. The API returns the answer and source text with page numbers.

The original indexed corpus is the EU AI Act. Answers are generated from retrieved text and should be checked against the original regulation for legal decisions.

## Technology

- **Frontend:** React, Vite, Tailwind CSS
- **Backend:** Python, FastAPI
- **Retrieval:** FAISS, BM25, and a Sentence Transformers CrossEncoder
- **Embeddings and answers:** Google Gemini API

## Requirements

- Python 3.10 or newer
- Node.js and npm
- A Google Gemini API key
- The checked-in FAISS index and metadata in `storage/vector_store/`

## Setup

Run these commands from the repository root.

### Backend

Create and activate a virtual environment, then install the Python dependencies:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt google-genai
```

`google-genai` is installed explicitly because the backend imports it but it is not currently listed in `requirements.txt`.

Set the required Gemini API key in your shell before starting the backend:

```bash
export GEMINI_API_KEY="your-gemini-api-key"
```

Alternatively, put `GEMINI_API_KEY=your-gemini-api-key` in a root-level `.env` file. The backend also accepts these optional settings:

| Variable | Default | Purpose |
| --- | --- | --- |
| `GEMINI_EMBEDDING_MODEL` | `gemini-embedding-001` | Gemini embedding model |
| `GEMINI_EMBEDDING_DIMENSIONS` | `768` | Embedding vector size; it must match the existing FAISS index |

Start the API from the repository root:

```bash
uvicorn app.main:app --reload
```

The API listens at `http://localhost:8000`. Interactive API documentation is available at `http://localhost:8000/docs`.

### Frontend

In a second terminal, from the repository root:

```bash
cd frontend
npm install
npm install -D tailwindcss @tailwindcss/vite
npm run dev
```

The extra Tailwind packages are needed by `frontend/vite.config.js` and `frontend/src/index.css`, but are not currently declared in `frontend/package.json`. Vite prints the local development URL (normally `http://localhost:5173`), which is the origin allowed by the API's CORS configuration.

## Using the API

List uploaded documents:

```bash
curl http://localhost:8000/documents/
```

Upload a PDF:

```bash
curl -X POST \
  -F "file=@./path/to/document.pdf" \
  http://localhost:8000/documents/upload
```

The upload endpoint accepts PDF files up to 20 MB. It returns a `document_id`; use that ID to limit later questions to the uploaded document.

Ask a question across all indexed documents:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question":"Which AI practices are prohibited?"}' \
  http://localhost:8000/chat/
```

Ask about one uploaded document:

```bash
curl -X POST \
  -H "Content-Type: application/json" \
  -d '{"question":"What are the main requirements?","document_id":"YOUR_DOCUMENT_ID"}' \
  http://localhost:8000/chat/
```

Questions must be between 3 and 2,000 characters. Chat responses contain an `answer` and a `sources` array with passage text and page numbers. The API also exposes `GET /` and `GET /health`.

## Project layout

```text
app/
  main.py                 FastAPI app, startup, health route, and CORS
  routes/                 Chat and PDF upload/list endpoints
  schemas/                Request and response models
  services/               PDF chunking, embeddings, retrieval, and RAG
storage/
  uploads/                Uploaded PDF files
  vector_store/           FAISS index and associated metadata
frontend/
  src/                    React application and styles
  package.json            Frontend scripts and dependencies
test_*.py                 Standalone development and model-check scripts
requirements.txt          Python dependencies
```

The scripts named `test_*.py` are standalone experiments rather than a configured automated test suite. Several require a Gemini API key, the local vector store, or an interactive terminal.
