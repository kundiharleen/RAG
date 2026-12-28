
from app.services.pdf_processor import extract_text_from_pdf
from app.services.chunking import create_chunks

pages = extract_text_from_pdf(
    "storage/uploads/eu_ai_act.pdf"
)

chunks = create_chunks(pages)

print("Total pages:", len(pages))
print("Total chunks:", len(chunks))

for index, chunk in enumerate(chunks[:3]):

    print("\nCHUNK:", index + 1)
    print("PAGE:", chunk["page_number"])
    print(chunk["text"][:300])
