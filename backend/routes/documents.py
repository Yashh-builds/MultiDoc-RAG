
import os

from fastapi import APIRouter, HTTPException

from backend.config import UPLOAD_DIR
from backend.services.vector_store import (
    list_documents,
    delete_document
)

router = APIRouter()


@router.get("/documents")
def get_documents():
    """List all indexed documents."""

    try:
        documents = list_documents()

        return {
            "total_documents": len(documents),
            "documents": documents
        }

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve documents: {str(e)}"
        )


@router.delete("/documents/{document_id}")
def remove_document(document_id: str):
    """Delete a document and its indexed chunks."""

    safe_filename = os.path.basename(document_id)

    if safe_filename != document_id:
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID"
        )

    try:
        deleted_chunks = delete_document(document_id)

        if deleted_chunks == 0:
            raise HTTPException(
                status_code=404,
                detail="Document not found in the index"
            )

        file_path = os.path.join(UPLOAD_DIR, document_id)

        if os.path.isfile(file_path):
            os.remove(file_path)

        return {
            "message": "Document deleted successfully",
            "document_id": document_id,
            "deleted_chunks": deleted_chunks
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to delete document: {str(e)}"
        )
