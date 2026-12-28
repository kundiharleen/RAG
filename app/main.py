
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.chat import router as chat_router
from app.services.vector_store import load_vector_store

from app.routes.documents import router as documents_router

@asynccontextmanager
async def lifespan(app: FastAPI):

    # Load the existing FAISS index and metadata once
    index, metadata = load_vector_store()

    app.state.vector_index = index
    app.state.metadata = metadata

    print("FAISS vector store loaded successfully!")
    print("Total vectors:", index.ntotal)

    yield

    print("FastAPI application shutting down.")


app = FastAPI(
    title="DocuMind AI",
    description="EU AI Act Document Intelligence Assistant",
    version="1.0.0",
    lifespan=lifespan
)


# Allow requests from the React development server
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {
        "message": "Welcome to DocuMind AI API",
        "status": "running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "vectors_loaded": app.state.vector_index.ntotal
    }


app.include_router(chat_router)
app.include_router(documents_router)
