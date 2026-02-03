"""
File Service

Handles file uploads, storage, and text extraction from various formats.
"""

import os
import shutil
from pathlib import Path
from typing import Optional

from fastapi import UploadFile
from PyPDF2 import PdfReader

from app.core.config import settings
from app.utils.exceptions import AIServiceError
from app.core.logging import get_logger

logger = get_logger(__name__)

class FileService:
    """Service for file management and text extraction."""

    UPLOAD_DIR = Path("uploads")

    @classmethod
    async def save_upload_file(cls, upload_file: UploadFile, filename: str) -> str:
        """
        Save uploaded file to disk.

        Args:
            upload_file: The uploaded file object
            filename: Target filename

        Returns:
            str: Path to saved file
        """
        try:
            cls.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
            file_path = cls.UPLOAD_DIR / filename
            
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(upload_file.file, buffer)
            
            return str(file_path)
        except Exception as e:
            logger.error(f"Failed to save file {filename}: {str(e)}")
            raise AIServiceError(f"File upload failed: {str(e)}")

    @classmethod
    async def extract_text(cls, file_path: str) -> str:
        """
        Extract text from a file based on extension.

        Args:
            file_path: Path to the file

        Returns:
            str: Extracted text
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        try:
            if path.suffix.lower() == ".pdf":
                return cls._extract_from_pdf(path)
            elif path.suffix.lower() == ".txt":
                return path.read_text(encoding="utf-8")
            else:
                # TODO: Add support for other formats (docx, etc.)
                logger.warning(f"Unsupported file format for text extraction: {path.suffix}")
                return ""
        except Exception as e:
            logger.error(f"Text extraction failed for {file_path}: {str(e)}")
            raise AIServiceError(f"Text extraction failed: {str(e)}")

    @staticmethod
    def _extract_from_pdf(path: Path) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            reader = PdfReader(str(path))
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"PDF extraction error: {str(e)}")
            raise
