from app.services.embedding import generate_embeddings

texts = [
    "The EU AI Act establishes rules for artificial intelligence.",
    "High-risk AI systems have specific regulatory requirements."
]

embeddings = generate_embeddings(
    texts,
    task_type="RETRIEVAL_DOCUMENT"
)

print("Number of embeddings:", len(embeddings))
print("Dimensions:", len(embeddings[0]))
print("First five values:", embeddings[0][:5])