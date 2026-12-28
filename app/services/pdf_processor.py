
import fitz


def extract_text_from_pdf(pdf_path: str):

    document = fitz.open(pdf_path)

    extracted_pages = []

    for page_number, page in enumerate(document, start=1):

        text = page.get_text("text")

        if text.strip():

            extracted_pages.append({
                "page_number": page_number,
                "text": text.strip()
            })

    document.close()

    return extracted_pages
