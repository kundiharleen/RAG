
import faiss
import numpy as np
import pickle
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parents[2]

VECTOR_STORE_DIR = BASE_DIR / "storage" / "vector_store"

INDEX_PATH = VECTOR_STORE_DIR / "faiss.index"
METADATA_PATH = VECTOR_STORE_DIR / "metadata.pkl"


def build_vector_store(embedded_chunks):

    # Extract embeddings from chunks
    vectors = np.array(
        [chunk["embedding"] for chunk in embedded_chunks],
        dtype=np.float32
    )

    # Normalize vectors for cosine similarity
    faiss.normalize_L2(vectors)

    dimension = vectors.shape[1]

    # Create FAISS index
    index = faiss.IndexFlatIP(dimension)

    # Add vectors to index
    index.add(vectors)

    # Store associated document information
    metadata = [
        {
            "text": chunk["text"],
            "page_number": chunk["page_number"]
        }
        for chunk in embedded_chunks
    ]

    return index, metadata


def add_to_vector_store(
    embedded_chunks,
    index,
    metadata,
    document_id,
    filename
):
    if not embedded_chunks:
        raise ValueError("No embedded chunks provided.")

    # Extract embeddings
    vectors = np.array(
        [chunk["embedding"] for chunk in embedded_chunks],
        dtype=np.float32
    )

    # Check embedding dimensions
    if vectors.ndim != 2 or vectors.shape[1] != index.d:
        raise ValueError("Embedding dimension does not match FAISS index.")

    # Normalize for cosine similarity
    faiss.normalize_L2(vectors)

    # Prepare metadata before modifying the index
    new_metadata = [
        {
            "text": chunk["text"],
            "page_number": chunk["page_number"],
            "document_id": document_id,
            "filename": filename
        }
        for chunk in embedded_chunks
    ]

    # Add vectors to existing FAISS index
    index.add(vectors)

    # Add corresponding metadata
    metadata.extend(new_metadata)

    # Save updated index and metadata
    save_vector_store(index, metadata)

    return index, metadata


def save_vector_store(index, metadata):

    VECTOR_STORE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    faiss.write_index(index, str(INDEX_PATH))

    with open(METADATA_PATH, "wb") as file:
        pickle.dump(metadata, file)


def load_vector_store():

    index = faiss.read_index(str(INDEX_PATH))

    with open(METADATA_PATH, "rb") as file:
        metadata = pickle.load(file)

    return index, metadata


def search_vector_store(query_embedding, index, metadata, top_k=5):

    query_vector = np.array(
        [query_embedding],
        dtype=np.float32
    )

    faiss.normalize_L2(query_vector)

    scores, indices = index.search(query_vector, top_k)

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({
            **metadata[idx],
            "similarity_score": float(score)
        })

    return results
