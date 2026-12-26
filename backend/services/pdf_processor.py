import pymupdf

def extract_pdf(file_path):
    """
    Extract text from every page of a PDF.
    """
    extracted_data = []

    pdf_document = pymupdf.open(file_path)

    for page_number, page in enumerate(pdf_document, start=1):
        text = page.get_text("text")

        if text.strip():
            extracted_data.append({
                "text": text,
                "page_number": page_number
            })

    pdf_document.close()

    return extracted_data