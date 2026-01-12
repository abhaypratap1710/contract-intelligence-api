import sqlite3
import json
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import logging

from app.config import settings

logger = logging.getLogger(__name__)


class Database:
    """SQLite database manager for contract metadata."""
    
    def __init__(self, db_path: Path = settings.db_path):
        self.db_path = db_path
        self._init_db()
    
    def _init_db(self):
        """Initialize database schema."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    document_id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL,
                    upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    page_count INTEGER,
                    file_size INTEGER,
                    text_content TEXT,
                    metadata TEXT
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS extracted_fields (
                    document_id TEXT PRIMARY KEY,
                    fields TEXT NOT NULL,
                    extracted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(document_id)
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS audit_results (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    document_id TEXT NOT NULL,
                    findings TEXT NOT NULL,
                    risk_score REAL,
                    audited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (document_id) REFERENCES documents(document_id)
                )
            """)
            
            conn.execute("""
                CREATE TABLE IF NOT EXISTS metrics (
                    key TEXT PRIMARY KEY,
                    value INTEGER DEFAULT 0
                )
            """)
            
            # Initialize metrics
            conn.execute("""
                INSERT OR IGNORE INTO metrics (key, value) VALUES
                ('documents_ingested', 0),
                ('questions_answered', 0),
                ('audits_performed', 0)
            """)
            
            conn.commit()
    
    def insert_document(self, document_id: str, filename: str, page_count: int,
                       file_size: int, text_content: str, metadata: Dict = None):
        """Insert document metadata."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO documents (document_id, filename, page_count, file_size, text_content, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (document_id, filename, page_count, file_size, text_content, 
                  json.dumps(metadata or {})))
            conn.commit()
        
        self._increment_metric('documents_ingested')
    
    def get_document(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get document by ID."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM documents WHERE document_id = ?
            """, (document_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_documents(self) -> List[Dict[str, Any]]:
        """Get all documents."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM documents ORDER BY upload_time DESC")
            return [dict(row) for row in cursor.fetchall()]
    
    def save_extracted_fields(self, document_id: str, fields: Dict[str, Any]):
        """Save extracted fields."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT OR REPLACE INTO extracted_fields (document_id, fields)
                VALUES (?, ?)
            """, (document_id, json.dumps(fields)))
            conn.commit()
    
    def get_extracted_fields(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get extracted fields for a document."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("""
                SELECT fields FROM extracted_fields WHERE document_id = ?
            """, (document_id,))
            row = cursor.fetchone()
            return json.loads(row[0]) if row else None
    
    def save_audit_results(self, document_id: str, findings: List[Dict], risk_score: float):
        """Save audit results."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                INSERT INTO audit_results (document_id, findings, risk_score)
                VALUES (?, ?, ?)
            """, (document_id, json.dumps(findings), risk_score))
            conn.commit()
        
        self._increment_metric('audits_performed')
    
    def get_latest_audit(self, document_id: str) -> Optional[Dict[str, Any]]:
        """Get latest audit results for a document."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("""
                SELECT * FROM audit_results 
                WHERE document_id = ? 
                ORDER BY audited_at DESC 
                LIMIT 1
            """, (document_id,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def _increment_metric(self, key: str):
        """Increment a metric counter."""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("""
                UPDATE metrics SET value = value + 1 WHERE key = ?
            """, (key,))
            conn.commit()
    
    def get_metrics(self) -> Dict[str, int]:
        """Get all metrics."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT key, value FROM metrics")
            return {row[0]: row[1] for row in cursor.fetchall()}
    
    def increment_questions_answered(self):
        """Increment questions answered counter."""
        self._increment_metric('questions_answered')


# Global database instance
db = Database()
