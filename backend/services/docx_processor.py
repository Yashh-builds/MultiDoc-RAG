
from docx import Document


def extract_docx(file_path):
    """
    Extract paragraphs and tables from a Word document.
    """

    document = Document(file_path)

    extracted_data = []

    for paragraph in document.paragraphs:

        text = paragraph.text.strip()

        if text:
            extracted_data.append({
                "text": text,
                "section": "paragraph"
            })

    for table_number, table in enumerate(document.tables, start=1):

        for row in table.rows:

            row_data = [
                cell.text.strip()
                for cell in row.cells
            ]

            extracted_data.append({
                "text": " | ".join(row_data),
                "section": f"table_{table_number}"
            })

    return extracted_data
