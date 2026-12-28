from app.services.chunking import load_chunks
from app.services.embedding import embed_chunks, generate_embeddings
from app.services.retrieval import retrieve
from app.services.vector_store import (
    build_vector_store,
    save_vector_store,
    load_vector_store,
    search_vector_store
)

REBUILD = False  # set to False after the first successful run

if REBUILD:
    chunks = load_chunks("storage/uploads/eu_ai_act.pdf")
    print("Total chunks:", len(chunks))

    index, metadata = build_vector_store(embed_chunks(chunks))
    save_vector_store(index, metadata)
    print("Vectors stored in FAISS:", index.ntotal)
else:
    index, metadata = load_vector_store()

question = "Which AI practices are prohibited?"

query_embedding = generate_embeddings(
    [question],
    task_type="RETRIEVAL_QUERY"
)[0]

searches = [
    ("FAISS only", search_vector_store(query_embedding, index, metadata, top_k=5)),
    ("Hybrid + rerank", retrieve(question, query_embedding, index, metadata, top_k=5)),
]

for name, results in searches:
    print(f"\n===== {name} =====")
    for i, result in enumerate(results, start=1):
        print(f"\nResult {i}")
        print("Page:", result["page_number"])
        print("Text:", result["text"][:300])