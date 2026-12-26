
import os
import uuid
import shutil

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.config import UPLOAD_DIR

from backend.services.pdf_processor import extract_pdf
from backend.services.docx_processor import extract_docx
from backend.services.excel_processor import extract_excel

from backend.services.chunker import chunk_documents
from backend.services.vector_store import index_chunks

router = APIRouter()

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".xlsx"}

os.makedirs(UPLOAD_DIR, exist_ok=True)


@router.post("/upload")
async def upload_documents(files: list[UploadFile] = File(...)):

    uploaded_documents = []

    for file in files:

        extension = os.path.splitext(file.filename)[1].lower()

        if extension not in SUPPORTED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported file format: {file.filename}"
            )

        unique_filename = f"{uuid.uuid4().hex}{extension}"
        file_path = os.path.join(UPLOAD_DIR, unique_filename)

        try:
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)

            if extension == ".pdf":
                extracted_data = extract_pdf(file_path)

            elif extension == ".docx":
                extracted_data = extract_docx(file_path)

            else:
                extracted_data = extract_excel(file_path)

            uploaded_documents.append({
                "original_filename": file.filename,
                "stored_filename": unique_filename,
                "file_type": extension,
                "content": extracted_data
            })

        except Exception as e:
            if os.path.exists(file_path):
                os.remove(file_path)

            raise HTTPException(
                status_code=500,
                detail=f"Error processing {file.filename}: {str(e)}"
            )

        finally:
            await file.close()

    # Step 1: Split extracted content into chunks
    chunks = chunk_documents(uploaded_documents)

    # Step 2: Generate embeddings and store in ChromaDB
    indexing_result = index_chunks(chunks)

    return {
        "message": "Documents uploaded, processed and indexed successfully",
        "total_files": len(uploaded_documents),
        "total_chunks": len(chunks),
        "indexing_result": indexing_result,
        "documents": [
            {
                "original_filename": doc["original_filename"],
                "file_type": doc["file_type"]
            }
            for doc in uploaded_documents
        ]
    }
