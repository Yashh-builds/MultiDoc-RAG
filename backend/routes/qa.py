
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from google import genai

from backend.config import GEMINI_API_KEY, GEMINI_MODEL
from backend.services.vector_store import search_chunks_by_document

router = APIRouter()

client = genai.Client(api_key=GEMINI_API_KEY)


class QuestionRequest(BaseModel):
    question: str


@router.post("/ask")
def ask_question(request: QuestionRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:
        # Retrieve and rerank relevant chunks
        results = search_chunks_by_document(
            question,
            top_k_per_document=8,
            final_top_k=10
        )

        if not results:
            raise HTTPException(
                status_code=404,
                detail="No relevant documents found"
            )

        # Prepare context with source identifiers
        context_parts = []
        source_map = {}

        for index, result in enumerate(results, start=1):

            metadata = result["metadata"]

            source = metadata.get("source", "Unknown")
            page = metadata.get("page_number", "N/A")
            sheet = metadata.get("sheet_name", "N/A")
            section = metadata.get("section", "N/A")

            source_id = f"S{index}"

            source_map[source_id] = {
                "filename": source,
                "page_number": page,
                "sheet_name": sheet,
                "section": section
            }

            context_parts.append(
                f"""
Source ID: {source_id}
Filename: {source}
Page: {page}
Sheet: {sheet}
Section: {section}
Content:
{result["text"]}
"""
            )

        context = "\n\n".join(context_parts)

        prompt = f"""
You are a reliable multi-document question-answering assistant.

Answer the user's question using ONLY the supplied document context.

Rules:
1. Use only information supported by the supplied documents.
2. Ignore irrelevant content.
3. Combine duplicate information when appropriate.
4. Never invent missing facts.
5. If the documents do not contain the answer, clearly say so.
6. Distinguish an internship offer from completed internship experience.
7. Cite supporting sources using their exact Source IDs, such as [S1].
8. Only cite sources that directly support the answer.
9. If multiple documents provide relevant information, combine their evidence.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{question}

Give a clear, structured answer with source citations.
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        if not response.text:
            raise HTTPException(
                status_code=502,
                detail="The AI model returned an empty response"
            )

        # Return source references for retrieved context.
        # Gemini's answer identifies which source IDs support its claims.
        return {
            "question": question,
            "answer": response.text,
            "sources": [
                {
                    "source_id": source_id,
                    **details
                }
                for source_id, details in source_map.items()
            ],
            "retrieved_chunks": len(results)
        }

    except HTTPException:
        raise

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(e)}"
        )
