
import os

from backend.config import UPLOAD_DIR
from backend.services.pdf_processor import extract_pdf
from backend.services.docx_processor import extract_docx
from backend.services.excel_processor import extract_excel
from backend.services.chunker import chunk_documents

import backend.services.vector_store as vector_store


def reindex_documents():

    print("\n========== CLEAN RE-INDEXING STARTED ==========\n")

    # Step 1: Find uploaded documents
    supported_extensions = {".pdf", ".docx", ".xlsx"}

    if not os.path.exists(UPLOAD_DIR):
        print("Upload directory does not exist.")
        return

    files = [
        filename
        for filename in os.listdir(UPLOAD_DIR)
        if os.path.splitext(filename)[1].lower() in supported_extensions
    ]

    if not files:
        print("No supported documents found in uploads folder.")
        return

    print("Documents found:", len(files))

    # Step 2: Delete old ChromaDB collection
    try:
        vector_store.client.delete_collection(
            name="multidoc_collection"
        )
        print("Old ChromaDB collection deleted.")

    except Exception:
        print("No old collection found.")

    # Step 3: Create a fresh collection
    vector_store.collection = (
        vector_store.client.get_or_create_collection(
            name="multidoc_collection",
            metadata={"hnsw:space": "cosine"}
        )
    )

    print("Fresh ChromaDB collection created.")

    # Step 4: Extract document content
    documents = []

    for filename in files:

        file_path = os.path.join(UPLOAD_DIR, filename)
        extension = os.path.splitext(filename)[1].lower()

        print("\nProcessing:", filename)

        try:

            if extension == ".pdf":
                content = extract_pdf(file_path)

            elif extension == ".docx":
                content = extract_docx(file_path)

            elif extension == ".xlsx":
                content = extract_excel(file_path)

            if not content:
                print("No extractable content found.")
                continue

            documents.append({
                "original_filename": filename,
                "file_type": extension,
                "content": content
            })

            print("Extraction successful.")

        except Exception as error:
            print("Extraction failed:", error)

    if not documents:
        print("\nNo documents could be extracted.")
        return

    # Step 5: Generate chunks
    chunks = chunk_documents(
        documents,
        chunk_size=700,
        chunk_overlap=150
    )

    print("\nTotal chunks generated:", len(chunks))

    # Step 6: Generate embeddings and store in ChromaDB
    result = vector_store.index_chunks(chunks)

    print("\n========== RE-INDEXING COMPLETED ==========")
    print("Documents processed:", len(documents))
    print("Total chunks:", len(chunks))
    print("Indexing result:", result)
    print(
        "Total records in ChromaDB:",
        vector_store.collection.count()
    )


if __name__ == "__main__":
    reindex_documents()
