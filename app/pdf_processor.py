import fitz  # PyMuPDF
from pathlib import Path
from typing import List, Tuple, Dict
import hashlib
import logging

logger = logging.getLogger(__name__)


class PDFProcessor:
    """Extract text and metadata from PDFs."""
    
    @staticmethod
    def extract_text_with_pages(pdf_path: Path) -> Tuple[str, List[Dict[str, any]], int]:
        """
        Extract text from PDF with page-level granularity.
        
        Returns:
            - Full text content
            - List of page data with text and metadata
            - Total page count
        """
        try:
            doc = fitz.open(pdf_path)
            full_text = []
            pages_data = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_text = page.get_text()
                
                full_text.append(page_text)
                pages_data.append({
                    'page_number': page_num + 1,
                    'text': page_text,
                    'char_start': sum(len(p['text']) for p in pages_data),
                    'char_end': sum(len(p['text']) for p in pages_data) + len(page_text)
                })
            
            doc.close()
            
            combined_text = "\n\n".join(full_text)
            return combined_text, pages_data, len(doc)
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {e}")
            raise
    
    @staticmethod
    def generate_document_id(filename: str, content: str) -> str:
        """Generate unique document ID based on filename and content."""
        hash_input = f"{filename}{content[:1000]}"
        return hashlib.sha256(hash_input.encode()).hexdigest()[:16]
    
    @staticmethod
    def chunk_text(text: str, chunk_size: int = 1000, overlap: int = 200) -> List[Dict[str, any]]:
        """
        Split text into overlapping chunks for vector storage.
        
        Args:
            text: Text to chunk
            chunk_size: Maximum characters per chunk
            overlap: Overlap between chunks
        
        Returns:
            List of chunks with metadata
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            chunk_text = text[start:end]
            
            # Try to break at sentence boundary
            if end < len(text):
                last_period = chunk_text.rfind('.')
                last_newline = chunk_text.rfind('\n')
                break_point = max(last_period, last_newline)
                
                if break_point > chunk_size * 0.5:  # Only break if we're past halfway
                    end = start + break_point + 1
                    chunk_text = text[start:end]
            
            chunks.append({
                'text': chunk_text.strip(),
                'char_start': start,
                'char_end': end
            })
            
            start = end - overlap
        
        return chunks
