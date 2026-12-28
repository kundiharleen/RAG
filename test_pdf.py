
from app.services.pdf_processor import extract_text_from_pdf

pdf_path = "storage/uploads/eu_ai_act.pdf"

pages = extract_text_from_pdf(pdf_path)

print("Total extracted pages:", len(pages))

for page in pages[:3]:

    print("\nPAGE:", page["page_number"])
    print(page["text"][:500])
