"""
Ingestion Service

Handles background processing of uploaded files, including text extraction,
summarization, and embedding generation.
"""

import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from app.core.database import AsyncSessionLocal
from app.models.database import Book, Document
from app.services.file_service import FileService
from app.services.llama_service import llama_service
from app.core.logging import get_logger

logger = get_logger(__name__)

async def process_book_ingestion(book_id: int, document_id: int):
    """
    Background task to process ingested book.
    
    1. Extract text from file
    2. Generate summary
    3. Generate embeddings
    4. Update database
    """
    logger.info(f"Starting ingestion for book {book_id}, document {document_id}")
    
    async with AsyncSessionLocal() as db:
        try:
            # Fetch document and book
            document = await db.get(Document, document_id)
            book = await db.get(Book, book_id)
            
            if not document or not book:
                logger.error("Document or Book not found during ingestion")
                return

            document.ingestion_status = "processing"
            await db.commit()

            # 1. Extract Text
            text_content = await FileService.extract_text(document.file_path)
            document.content = text_content
            
            if not text_content:
                raise Exception("No text content extracted")

            # 2. Generate Summary
            # Use first 5000 chars for summary prompt to avoid token limits
            summary_context = text_content[:10000] 
            summary = await llama_service.generate_summary(summary_context)
            book.summary = summary
            
            # 3. Generate Embeddings (for the whole text or chunks? For MVP, chunking is better but simple avg or truncated is faster)
            # For decent RAG, we should chunk.
            # Let's simple chunk for now: 500 chars overlap 50
            # For this MVP, we will just embed the first 2 chunks or so, or aggregate.
            # Ideally we'd store multiple chunks in a DocumentChunk table.
            # Given the constraints, I'll store the embedding of the *Summary* or first chunk for document retrieval level
            # OR I can just embed the text if it's not too huge.
            # Let's embed the summary + first 1000 chars for retrieval relevance.
            
            embedding_text = summary + "\n" + text_content[:2000]
            embeddings = await llama_service.generate_embeddings(embedding_text)
            document.embedding_vector = json.dumps(embeddings)
            
            document.ingestion_status = "completed"
            document.is_ingested = True
            
            await db.commit()
            logger.info(f"Ingestion completed for book {book_id}")

        except Exception as e:
            logger.error(f"Ingestion failed for book {book_id}: {str(e)}")
            if document:
                document.ingestion_status = "failed"
                document.ingestion_error = str(e)
                await db.commit()
