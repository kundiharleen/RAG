
import re
from rank_bm25 import BM25Okapi
from sentence_transformers import CrossEncoder

from app.services.vector_store import search_vector_store

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")

ORIGINAL_DOCUMENT_ID = "eu-ai-act-original"
ORIGINAL_DOCUMENT_NAME = "EU AI Act.pdf"


def tok(text):
    return re.findall(r"\w+", text.lower())


def get_document_id(chunk):
    # Existing EU AI Act chunks predate document_id metadata.
    return chunk.get("document_id", ORIGINAL_DOCUMENT_ID)


def retrieve(
    question,
    query_embedding,
    index,
    metadata,
    top_k=5,
    document_id=None
):
    # 1. Filter metadata if a document is selected
    if document_id:
        eligible_indices = [
            i for i, chunk in enumerate(metadata)
            if get_document_id(chunk) == document_id
        ]
    else:
        eligible_indices = list(range(len(metadata)))

    if not eligible_indices:
        return []

    eligible_metadata = [metadata[i] for i in eligible_indices]

    # 2. Dense retrieval using FAISS
    # Search all vectors first so filtering cannot miss relevant passages.
    dense = search_vector_store(
        query_embedding,
        index,
        metadata,
        top_k=index.ntotal
    )

    dense = [
        chunk for chunk in dense
        if not document_id or get_document_id(chunk) == document_id
    ]

    dense = dense[:20]

    # 3. Keyword retrieval using BM25
    tokenized_documents = [
        tok(chunk["text"]) for chunk in eligible_metadata
    ]

    bm25 = BM25Okapi(tokenized_documents)
    scores = bm25.get_scores(tok(question))

    best_positions = sorted(
        range(len(eligible_metadata)),
        key=lambda i: -scores[i]
    )[:20]

    keyword_candidates = [
        eligible_metadata[i] for i in best_positions
    ]

    # 4. Merge candidates without mixing documents
    candidates = {}

    for chunk in dense + keyword_candidates:
        key = (get_document_id(chunk), chunk["text"])
        candidates.setdefault(key, chunk)

    candidates = list(candidates.values())

    if not candidates:
        return []

    # 5. Rerank candidates
    rerank_scores = reranker.predict([
        (question, chunk["text"]) for chunk in candidates
    ])

    order = sorted(
        range(len(candidates)),
        key=lambda i: -rerank_scores[i]
    )[:top_k]

    return [
        {
            **candidates[i],
            "rerank_score": float(rerank_scores[i])
        }
        for i in order
    ]
