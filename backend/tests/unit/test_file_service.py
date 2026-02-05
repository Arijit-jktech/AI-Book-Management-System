"""
Unit tests for file service.
"""

import os
from pathlib import Path
from unittest.mock import MagicMock, patch, mock_open
import pytest
from fastapi import UploadFile
from app.services.file_service import FileService
from app.utils.exceptions import AIServiceError

@pytest.mark.asyncio
async def test_save_upload_file_success():
    """Test successful file save."""
    mock_file = MagicMock(spec=UploadFile)
    mock_file.file = MagicMock()
    filename = "test.txt"
    
    with patch("pathlib.Path.mkdir") as mock_mkdir, \
         patch("builtins.open", mock_open()) as mocked_file, \
         patch("shutil.copyfileobj") as mock_copy:
        
        path = await FileService.save_upload_file(mock_file, filename)
        
        # Check if directory was created
        mock_mkdir.assert_called_once_with(parents=True, exist_ok=True)
        # Check if file was opened for writing in binary mode
        expected_path = Path("uploads") / filename
        mocked_file.assert_called_once_with(expected_path, "wb")
        # Check if copyfileobj was called
        mock_copy.assert_called_once()
        assert path == str(expected_path)

@pytest.mark.asyncio
async def test_save_upload_file_failure():
    """Test file save failure."""
    mock_file = MagicMock(spec=UploadFile)
    filename = "test.txt"
    
    with patch("pathlib.Path.mkdir", side_effect=Exception("Disk full")):
        with pytest.raises(AIServiceError) as exc_info:
            await FileService.save_upload_file(mock_file, filename)
        assert "File upload failed" in str(exc_info.value)

@pytest.mark.asyncio
async def test_extract_text_txt_success():
    """Test text extraction from .txt file."""
    file_path = "uploads/test.txt"
    content = "Hello World"
    
    with patch("pathlib.Path.exists", return_value=True), \
         patch("pathlib.Path.read_text", return_value=content) as mock_read:
        
        extracted = await FileService.extract_text(file_path)
        assert extracted == content
        mock_read.assert_called_once_with(encoding="utf-8")

@pytest.mark.asyncio
async def test_extract_text_pdf_success():
    """Test text extraction from .pdf file."""
    file_path = "uploads/test.pdf"
    
    mock_page = MagicMock()
    mock_page.extract_text.return_value = "PDF Content"
    
    mock_reader = MagicMock()
    mock_reader.pages = [mock_page]
    
    with patch("pathlib.Path.exists", return_value=True), \
         patch("app.services.file_service.PdfReader", return_value=mock_reader):
        
        extracted = await FileService.extract_text(file_path)
        assert "PDF Content" in extracted

@pytest.mark.asyncio
async def test_extract_text_not_found():
    """Test extraction when file doesn't exist."""
    file_path = "uploads/nonexistent.txt"
    
    with patch("pathlib.Path.exists", return_value=False):
        with pytest.raises(FileNotFoundError):
            await FileService.extract_text(file_path)

@pytest.mark.asyncio
async def test_extract_text_unsupported_format():
    """Test extraction with unsupported format."""
    file_path = "uploads/test.exe"
    
    with patch("pathlib.Path.exists", return_value=True):
        extracted = await FileService.extract_text(file_path)
        assert extracted == ""

@pytest.mark.asyncio
async def test_extract_text_failure():
    """Test extraction failure handling."""
    file_path = "uploads/test.txt"
    
    with patch("pathlib.Path.exists", return_value=True), \
         patch("pathlib.Path.read_text", side_effect=Exception("Read error")):
        with pytest.raises(AIServiceError) as exc_info:
            await FileService.extract_text(file_path)
        assert "Text extraction failed" in str(exc_info.value)
