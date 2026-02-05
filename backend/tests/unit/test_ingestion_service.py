"""
Unit tests for ingestion service.
"""

from unittest.mock import AsyncMock, patch, MagicMock
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Book, Document
from app.services.ingestion_service import process_book_ingestion

@pytest.mark.asyncio
async def test_process_book_ingestion_success():
    """Test successful book ingestion process."""
    book_id = 1
    document_id = 1
    
    # Mocking Database session and models
    mock_db = AsyncMock(spec=AsyncSession)
    mock_document = MagicMock(spec=Document)
    mock_document.file_path = "test.txt"
    mock_book = MagicMock(spec=Book)
    
    # Use explicit side effect to ensure correct return values
    async def mock_get(model, id):
        if model == Document: return mock_document
        if model == Book: return mock_book
        return None
    mock_db.get.side_effect = mock_get
    
    with patch("app.services.ingestion_service.AsyncSessionLocal") as mock_session_local, \
         patch("app.services.ingestion_service.FileService.extract_text", new_callable=AsyncMock) as mock_extract, \
         patch("app.services.ingestion_service.llama_service.generate_summary", new_callable=AsyncMock) as mock_summary, \
         patch("app.services.ingestion_service.llama_service.generate_embeddings", new_callable=AsyncMock) as mock_embeddings:
        
        mock_session_local.return_value.__aenter__.return_value = mock_db
        mock_extract.return_value = "Extracted Text Content"
        mock_summary.return_value = "Book Summary"
        mock_embeddings.return_value = [0.1, 0.2]
        
        await process_book_ingestion(book_id, document_id)
        
        # Verify status updates
        assert mock_document.ingestion_status == "completed"
        assert mock_document.is_ingested is True
        assert mock_book.summary == "Book Summary"
        
        # Verify commits
        assert mock_db.commit.call_count >= 2
        mock_extract.assert_called_once_with("test.txt")

@pytest.mark.asyncio
async def test_process_book_ingestion_not_found():
    """Test ingestion when book or document is not found."""
    mock_db = AsyncMock(spec=AsyncSession)
    mock_db.get.return_value = None # Not found
    
    with patch("app.services.ingestion_service.AsyncSessionLocal") as mock_session_local:
        mock_session_local.return_value.__aenter__.return_value = mock_db
        
        await process_book_ingestion(1, 1)
        
        # Should return early without trying to extract text
        mock_db.commit.assert_not_called()

@pytest.mark.asyncio
async def test_process_book_ingestion_failure():
    """Test ingestion failure handling."""
    book_id = 1
    document_id = 1
    
    mock_db = AsyncMock(spec=AsyncSession)
    mock_document = MagicMock(spec=Document)
    mock_book = MagicMock(spec=Book)
    
    async def mock_get(model, id):
        if model == Document: return mock_document
        if model == Book: return mock_book
        return None
    mock_db.get.side_effect = mock_get
    
    with patch("app.services.ingestion_service.AsyncSessionLocal") as mock_session_local, \
         patch("app.services.ingestion_service.FileService.extract_text", side_effect=Exception("Extraction Failed")):
        
        mock_session_local.return_value.__aenter__.return_value = mock_db
        
        await process_book_ingestion(book_id, document_id)
        
        # Verify status updated to failed
        assert mock_document.ingestion_status == "failed"
        assert "Extraction Failed" in mock_document.ingestion_error
        mock_db.commit.assert_called()
