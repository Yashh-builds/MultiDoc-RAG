
from langchain_text_splitters import RecursiveCharacterTextSplitter


def chunk_documents(documents, chunk_size=700, chunk_overlap=150):
    """
    Split extracted document content into chunks.
    Preserve original filename and document metadata.
    """

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""]
    )

    all_chunks = []

    for document in documents:

        for section in document["content"]:

            text = section.get("text", "")

            if not text.strip():
                continue

            metadata = {
                "source": document["original_filename"],
                "document_id": document["stored_filename"],
                "file_type": document["file_type"]
            }

            if "page_number" in section:
                metadata["page_number"] = section["page_number"]

            if "sheet_name" in section:
                metadata["sheet_name"] = section["sheet_name"]

            if "section" in section:
                metadata["section"] = section["section"]

            chunks = splitter.split_text(text)

            for chunk in chunks:
                all_chunks.append({
                    "text": chunk,
                    "metadata": metadata.copy()
                })

    return all_chunks
