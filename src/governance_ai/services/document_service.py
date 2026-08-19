"""
Document processing services for the Governance AI Agent Platform.
"""
import os
import logging
from typing import Optional, Dict, Any
from pathlib import Path

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Service for processing various document formats."""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
    
    def save_document(self, file_content: bytes, filename: str) -> str:
        """Save uploaded document to disk."""
        file_path = self.data_dir / filename
        with open(file_path, 'wb') as f:
            f.write(file_content)
        logger.info(f"Document saved: {file_path}")
        return str(file_path)
    
    def extract_text(self, file_path: str) -> Optional[str]:
        """Extract text from a document based on its extension."""
        path = Path(file_path)
        ext = path.suffix.lower()
        
        try:
            if ext == '.pdf':
                return self._extract_from_pdf(path)
            elif ext == '.docx':
                return self._extract_from_docx(path)
            elif ext in ['.txt', '.md']:
                return self._extract_from_text(path)
            else:
                logger.warning(f"Unsupported file type: {ext}")
                return None
        except Exception as e:
            logger.error(f"Text extraction failed for {file_path}: {str(e)}")
            return None
    
    def _extract_from_pdf(self, path: Path) -> Optional[str]:
        """Extract text from PDF files."""
        try:
            from pypdf import PdfReader
            reader = PdfReader(str(path))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except ImportError:
            logger.warning("pypdf not installed, PDF extraction unavailable")
            return None
    
    def _extract_from_docx(self, path: Path) -> Optional[str]:
        """Extract text from Word documents."""
        try:
            from docx import Document
            doc = Document(str(path))
            text = "\n".join([para.text for para in doc.paragraphs])
            return text.strip()
        except ImportError:
            logger.warning("python-docx not installed, DOCX extraction unavailable")
            return None
    
    def _extract_from_text(self, path: Path) -> Optional[str]:
        """Extract text from plain text files."""
        with open(path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    
    def validate_file(self, file_path: str, max_size_mb: int = 50) -> bool:
        """Validate file exists and is within size limits."""
        path = Path(file_path)
        
        if not path.exists():
            logger.error(f"File does not exist: {file_path}")
            return False
        
        size_mb = path.stat().st_size / (1024 * 1024)
        if size_mb > max_size_mb:
            logger.error(f"File too large: {size_mb:.2f}MB > {max_size_mb}MB")
            return False
        
        return True
