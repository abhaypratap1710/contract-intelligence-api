import chromadb
from chromadb.config import Settings as ChromaSettings
from typing import List, Dict, Optional
import logging
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


class VectorStore:
    """ChromaDB vector store for semantic search."""
    
    def __init__(self):
        self.client = chromadb.PersistentClient(
            path=str(settings.chroma_path),
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        self.collection = self.client.get_or_create_collection(
            name="contracts",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_document_chunks(self, document_id: str, chunks: List[Dict[str, any]], 
                           pages_data: List[Dict[str, any]]):
        """
        Add document chunks to vector store.
        
        Args:
            document_id: Unique document identifier
            chunks: List of text chunks with metadata
            pages_data: Page-level data for mapping chunks to pages
        """
        try:
            ids = []
            texts = []
            metadatas = []
            
            for i, chunk in enumerate(chunks):
                chunk_id = f"{document_id}_chunk_{i}"
                
                # Find which page this chunk belongs to
                page_num = self._find_page_for_chunk(chunk, pages_data)
                
                ids.append(chunk_id)
                texts.append(chunk['text'])
                metadatas.append({
                    'document_id': document_id,
                    'chunk_index': i,
                    'char_start': chunk['char_start'],
                    'char_end': chunk['char_end'],
                    'page': page_num
                })
            
            self.collection.add(
                ids=ids,
                documents=texts,
                metadatas=metadatas
            )
            
            logger.info(f"Added {len(chunks)} chunks for document {document_id}")
            
        except Exception as e:
            logger.error(f"Error adding document chunks: {e}")
            raise
    
    def search(self, query: str, document_ids: Optional[List[str]] = None, 
               n_results: int = 5) -> List[Dict]:
        """
        Search for relevant chunks.
        
        Args:
            query: Search query
            document_ids: Optional filter by document IDs
            n_results: Number of results to return
        
        Returns:
            List of results with text and metadata
        """
        try:
            where_filter = None
            if document_ids:
                where_filter = {"document_id": {"$in": document_ids}}
            
            results = self.collection.query(
                query_texts=[query],
                n_results=n_results,
                where=where_filter
            )
            
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i in range(len(results['documents'][0])):
                    formatted_results.append({
                        'text': results['documents'][0][i],
                        'metadata': results['metadatas'][0][i],
                        'distance': results['distances'][0][i] if 'distances' in results else None
                    })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {e}")
            raise
    
    def delete_document(self, document_id: str):
        """Delete all chunks for a document."""
        try:
            # Get all chunk IDs for this document
            results = self.collection.get(
                where={"document_id": document_id}
            )
            
            if results['ids']:
                self.collection.delete(ids=results['ids'])
                logger.info(f"Deleted {len(results['ids'])} chunks for document {document_id}")
                
        except Exception as e:
            logger.error(f"Error deleting document chunks: {e}")
            raise
    
    def _find_page_for_chunk(self, chunk: Dict, pages_data: List[Dict]) -> int:
        """Find which page a chunk belongs to based on character position."""
        chunk_start = chunk['char_start']
        
        for page in pages_data:
            if page['char_start'] <= chunk_start < page['char_end']:
                return page['page_number']
        
        # Default to last page if not found
        return pages_data[-1]['page_number'] if pages_data else 1


# Global vector store instance
vector_store = VectorStore()
