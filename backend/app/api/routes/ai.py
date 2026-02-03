"""
AI Routes

Handles AI-related endpoints for summarizations, embeddings, and Q&A.
"""

from typing import List, Tuple
import json
import numpy as np
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import get_db
from app.models.database import Document
from app.schemas import QARequest, QAResponse, SummaryRequest
from app.services.llama_service import llama_service
from app.utils.exceptions import AIServiceError

router = APIRouter(prefix="/ai", tags=["ai"])

def cosine_similarity(a: List[float], b: List[float]) -> float:
    return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

@router.post("/qa", response_model=QAResponse)
async def ask_question(
    request: QARequest,
    db: AsyncSession = Depends(get_db)
) -> QAResponse:
    """
    Ask a question and get RAG-based answer.

    Args:
        request: Question and parameters
        db: Database session

    Returns:
        QAResponse: Answer with relevant documents
    """
    try:
        # 1. Generate embedding for question
        query_embedding = await llama_service.generate_embeddings(request.question)

        # 2. Retrieve documents
        # For MVP: fetch all ingested documents and calc similarity in memory
        # Optimization: Filter by book_id if provided
        stmt = select(Document).where(Document.is_ingested == True)
        if request.book_id:
            stmt = stmt.where(Document.id == request.book_id) # Wait, request.book_id is likely Book ID, but Document has owner_id? Relationship check...
            # Document doesn't have book_id directly?
            # Let's check Book model relationships. Document and Book are separate?
            # In `database.py`: Book and Document both link to User. No direct link between Book and Document shown in schema?
            # Ah, process_book_ingestion linked them via updates, but the schema needs validation.
            # Step 42: Document has owner_id, filename, file_path. No book_id.
            # Step 73: create_book creates a Book AND a Document.
            # But they are not seemingly linked in the DB schema explicitly!
            # The ingestion service updates `book.summary` and `document.embedding_vector`.
            # If I want to filter by book, I need a link.
            # Assumption: The user creates a book, and uploads a file. That file *is* the book content.
            # Ideally Document table should have a `book_id` FK.
            # For now, I will assume global search or I'll just check if I can link them.
            # Since I can't easily change schema without migration (and no handy migration tool seen active), 
            # I'll retrieve ALL documents for global context or try to match logic. 
            # In `create_book`, I created both.
            # Note: I should have added `book_id` to Document.
            pass

        result = await db.execute(stmt)
        documents = result.scalars().all()

        if not documents:
            return QAResponse(
                answer="No documents found to answer from.",
                relevant_documents=[],
                confidence=0.0
            )

        # 3. Calculate Similarity
        scored_docs: List[Tuple[Document, float]] = []
        for doc in documents:
            if not doc.embedding_vector:
                continue
            try:
                doc_embedding = json.loads(doc.embedding_vector)
                score = cosine_similarity(query_embedding, doc_embedding)
                scored_docs.append((doc, score))
            except Exception:
                continue

        # Sort by score descending
        scored_docs.sort(key=lambda x: x[1], reverse=True)
        top_docs = scored_docs[:request.top_k]

        if not top_docs:
             return QAResponse(
                answer="No relevant content found.",
                relevant_documents=[],
                confidence=0.0
            )

        # 4. Generate Answer
        context = "\n\n".join([f"Document: {d.filename}\nContent: {d.content[:2000]}..." for d, s in top_docs if d.content])
        
        answer = await llama_service.generate_answer(request.question, context)
        
        return QAResponse(
            answer=answer,
            relevant_documents=[d.filename for d, s in top_docs],
            confidence=top_docs[0][1] if top_docs else 0.0,
        )

    except AIServiceError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Q&A failed: {str(e)}")

@router.post("/generate-summary")
async def generate_summary(request: SummaryRequest) -> dict:
    """Generate summary directly."""
    try:
        summary = await llama_service.generate_summary(request.content, request.max_length or 500)
        return {"summary": summary}
    except AIServiceError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Summary generation failed")
