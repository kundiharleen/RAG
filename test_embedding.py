
from pickle import load

from app.services.pdf_processor import extract_text_from_pdf
from app.services.chunking import load_chunks
from app.services.embedding import embed_chunks

# Step 1: Extract PDF text
pages = extract_text_from_pdf("storage/uploads/eu_ai_act.pdf")
chunks = load_chunks("storage/uploads/eu_ai_act.pdf")

# Step 2: Create chunks
chunks = load_chunks("storage/uploads/eu_ai_act.pdf")

# Step 3: Test embeddings on just 3 chunks
embedded_chunks = embed_chunks(chunks[:3])

print("Total embedded chunks:", len(embedded_chunks))

for i, chunk in enumerate(embedded_chunks):
    print("\nChunk:", i + 1)
    print("Page:", chunk["page_number"])
    print("Embedding dimensions:", len(chunk["embedding"]))
    print("First 5 values:", chunk["embedding"][:5])
