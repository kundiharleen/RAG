
from fastapi import APIRouter, UploadFile, File, HTTPException, Request
from pathlib import Path
from uuid import uuid4

from app.services.chunking import load_chunks
from app.services.embedding import embed_chunks
from app.services.vector_store import add_to_vector_store


router = APIRouter(prefix="/documents", tags=["Documents"])

BASE_DIR = Path(__file__).resolve().parents[2]
UPLOAD_DIR = BASE_DIR / "storage" / "uploads"

MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


@router.post("/upload")
async def upload_document(
    request: Request,
    file: UploadFile = File(...)
):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    content = await file.read()

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File size must not exceed 20 MB."
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file."
        )

    document_id = str(uuid4())
    filename = Path(file.filename).name

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

    file_path = UPLOAD_DIR / f"{document_id}.pdf"

    try:
        # 1. Save uploaded PDF
        file_path.write_bytes(content)

        # 2. Extract text and create chunks
        chunks = load_chunks(str(file_path))

        if not chunks:
            raise ValueError("No readable text found in the PDF.")

        # 3. Generate embeddings
        embedded_chunks = embed_chunks(chunks)

        # 4. Add vectors to existing FAISS index
        index = request.app.state.vector_index
        metadata = request.app.state.metadata

        index, metadata = add_to_vector_store(
            embedded_chunks,
            index,
            metadata,
            document_id,
            filename
        )

        # 5. Update application state
        request.app.state.vector_index = index
        request.app.state.metadata = metadata

        return {
            "message": "Document uploaded and indexed successfully.",
            "document_id": document_id,
            "filename": filename,
            "total_chunks": len(chunks),
            "total_vectors": index.ntotal
        }

    except Exception as error:
        if file_path.exists():
            file_path.unlink()

        print(f"Document upload error: {error}")

        raise HTTPException(
            status_code=500,
            detail="Document processing failed."
        )

    finally:
        await file.close()


@router.get("/")
def list_documents(request: Request):
    metadata = request.app.state.metadata

    documents = {}

    for chunk in metadata:
        document_id = chunk.get("document_id")

        if not document_id:
            continue

        if document_id not in documents:
            documents[document_id] = {
                "document_id": document_id,
                "filename": chunk.get("filename"),
                "total_chunks": 0
            }

        documents[document_id]["total_chunks"] += 1

    return {
        "documents": list(documents.values()),
        "total_documents": len(documents)
    }
