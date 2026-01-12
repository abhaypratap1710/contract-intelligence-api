from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum


class DocumentMetadata(BaseModel):
    """Document metadata."""
    document_id: str
    filename: str
    upload_time: datetime
    page_count: int
    file_size: int


class IngestResponse(BaseModel):
    """Response for document ingestion."""
    document_ids: List[str]
    metadata: List[DocumentMetadata]


class Party(BaseModel):
    """Contract party."""
    name: str
    role: Optional[str] = None  # e.g., "Buyer", "Seller", "Client"


class Signatory(BaseModel):
    """Contract signatory."""
    name: str
    title: Optional[str] = None


class LiabilityCap(BaseModel):
    """Liability cap information."""
    amount: Optional[float] = None
    currency: Optional[str] = None
    description: Optional[str] = None


class ExtractedFields(BaseModel):
    """Extracted contract fields."""
    document_id: str
    parties: List[Party] = Field(default_factory=list)
    effective_date: Optional[str] = None
    term: Optional[str] = None
    governing_law: Optional[str] = None
    payment_terms: Optional[str] = None
    termination: Optional[str] = None
    auto_renewal: Optional[str] = None
    confidentiality: Optional[str] = None
    indemnity: Optional[str] = None
    liability_cap: Optional[LiabilityCap] = None
    signatories: List[Signatory] = Field(default_factory=list)


class Citation(BaseModel):
    """Citation with source information."""
    document_id: str
    page: Optional[int] = None
    text_snippet: str
    char_start: Optional[int] = None
    char_end: Optional[int] = None


class AskRequest(BaseModel):
    """Request for question answering."""
    question: str
    document_ids: Optional[List[str]] = None  # Filter by specific docs


class AskResponse(BaseModel):
    """Response for question answering."""
    answer: str
    citations: List[Citation]
    confidence: Optional[float] = None


class RiskSeverity(str, Enum):
    """Risk severity levels."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskFinding(BaseModel):
    """Risk audit finding."""
    clause_type: str
    severity: RiskSeverity
    description: str
    evidence: str
    document_id: str
    page: Optional[int] = None
    recommendation: Optional[str] = None


class AuditResponse(BaseModel):
    """Response for risk audit."""
    document_id: str
    findings: List[RiskFinding]
    risk_score: float  # 0-100
    summary: str


class WebhookEvent(BaseModel):
    """Webhook event payload."""
    event_type: str  # "extraction_complete", "audit_complete"
    document_id: str
    timestamp: datetime
    data: Dict[str, Any]


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: datetime
    version: str


class MetricsResponse(BaseModel):
    """Metrics response."""
    documents_ingested: int
    total_pages_processed: int
    questions_answered: int
    audits_performed: int
    uptime_seconds: float
