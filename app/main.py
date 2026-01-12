from fastapi import FastAPI, File, UploadFile, HTTPException, BackgroundTasks, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Optional
import logging
import time
from datetime import datetime
from pathlib import Path
import json
import asyncio

from app.config import settings
from app.models import (
    IngestResponse, DocumentMetadata, ExtractedFields, 
    AskRequest, AskResponse, AuditResponse, Citation,
    HealthResponse, MetricsResponse
)
from app.database import db
from app.pdf_processor import PDFProcessor
from app.vector_store import vector_store
from app.llm_service import llm_service
from app.risk_auditor import risk_auditor
from app.webhook_service import webhook_service

# Configure logging
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Contract Intelligence API",
    description="Production-grade API for contract analysis, extraction, and risk auditing",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Track startup time for metrics
STARTUP_TIME = time.time()


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    logger.info("Starting Contract Intelligence API...")
    await webhook_service.start()
    logger.info("API started successfully")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown."""
    logger.info("Shutting down...")
    await webhook_service.stop()


@app.post("/ingest", response_model=IngestResponse, tags=["Documents"])
async def ingest_documents(
    files: List[UploadFile] = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Ingest one or more PDF documents.
    
    - Extracts text and metadata
    - Stores in database and vector store
    - Returns document IDs for further processing
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files provided")
    
    document_ids = []
    metadata_list = []
    
    for file in files:
        if not file.filename.endswith('.pdf'):
            raise HTTPException(status_code=400, detail=f"File {file.filename} is not a PDF")
        
        try:
            # Save uploaded file
            file_path = settings.upload_dir / file.filename
            content = await file.read()
            
            with open(file_path, 'wb') as f:
                f.write(content)
            
            # Process PDF
            logger.info(f"Processing {file.filename}...")
            full_text, pages_data, page_count = PDFProcessor.extract_text_with_pages(file_path)
            
            # Generate document ID
            document_id = PDFProcessor.generate_document_id(file.filename, full_text)
            
            # Store in database
            db.insert_document(
                document_id=document_id,
                filename=file.filename,
                page_count=page_count,
                file_size=len(content),
                text_content=full_text,
                metadata={'pages': len(pages_data)}
            )
            
            # Create chunks and add to vector store
            chunks = PDFProcessor.chunk_text(full_text)
            vector_store.add_document_chunks(document_id, chunks, pages_data)
            
            document_ids.append(document_id)
            metadata_list.append(DocumentMetadata(
                document_id=document_id,
                filename=file.filename,
                upload_time=datetime.utcnow(),
                page_count=page_count,
                file_size=len(content)
            ))
            
            logger.info(f"Successfully ingested {file.filename} as {document_id}")
            
        except Exception as e:
            logger.error(f"Error processing {file.filename}: {e}")
            raise HTTPException(status_code=500, detail=f"Error processing {file.filename}: {str(e)}")
    
    return IngestResponse(
        document_ids=document_ids,
        metadata=metadata_list
    )


@app.post("/extract", response_model=ExtractedFields, tags=["Extraction"])
async def extract_fields(
    document_id: str,
    webhook_url: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Extract structured fields from a contract.
    
    Returns:
    - parties, effective_date, term, governing_law, payment_terms
    - termination, auto_renewal, confidentiality, indemnity
    - liability_cap (amount + currency), signatories
    """
    # Retrieve document
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    # Check if already extracted
    existing = db.get_extracted_fields(document_id)
    if existing:
        logger.info(f"Returning cached extraction for {document_id}")
        return ExtractedFields(**existing)
    
    try:
        logger.info(f"Extracting fields from {document_id}...")
        
        # Extract fields using LLM or rules
        extracted = llm_service.extract_fields(doc['text_content'], document_id)
        
        # Save to database
        db.save_extracted_fields(document_id, extracted)
        
        # Send webhook if requested
        if webhook_url:
            background_tasks.add_task(
                webhook_service.send_event,
                webhook_url,
                "extraction_complete",
                document_id,
                extracted
            )
        
        logger.info(f"Extraction complete for {document_id}")
        return ExtractedFields(**extracted)
        
    except Exception as e:
        logger.error(f"Extraction error for {document_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")


@app.post("/ask", response_model=AskResponse, tags=["Question Answering"])
async def ask_question(request: AskRequest):
    """
    Answer questions about contracts using RAG.
    
    - Retrieves relevant context from vector store
    - Generates answer grounded in documents
    - Returns citations with page numbers and character ranges
    """
    try:
        logger.info(f"Answering question: {request.question}")
        
        # Search vector store for relevant chunks
        results = vector_store.search(
            query=request.question,
            document_ids=request.document_ids,
            n_results=5
        )
        
        if not results:
            return AskResponse(
                answer="No relevant information found in the uploaded documents.",
                citations=[],
                confidence=0.0
            )
        
        # Generate answer using LLM or simple extraction
        answer, confidence = llm_service.answer_question(request.question, results)
        
        # Build citations
        citations = []
        for result in results[:3]:  # Top 3 citations
            metadata = result['metadata']
            citations.append(Citation(
                document_id=metadata['document_id'],
                page=metadata.get('page'),
                text_snippet=result['text'][:200] + "..." if len(result['text']) > 200 else result['text'],
                char_start=metadata.get('char_start'),
                char_end=metadata.get('char_end')
            ))
        
        # Track metric
        db.increment_questions_answered()
        
        return AskResponse(
            answer=answer,
            citations=citations,
            confidence=confidence
        )
        
    except Exception as e:
        logger.error(f"Error answering question: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.get("/ask/stream", tags=["Question Answering"])
async def ask_question_stream(
    question: str = Query(..., description="Question to answer"),
    document_ids: Optional[str] = Query(None, description="Comma-separated document IDs")
):
    """
    Stream answer tokens using Server-Sent Events (SSE).
    
    This endpoint streams the answer token-by-token for better UX.
    """
    async def event_generator():
        try:
            # Parse document IDs
            doc_ids = document_ids.split(',') if document_ids else None
            
            # Search for context
            results = vector_store.search(
                query=question,
                document_ids=doc_ids,
                n_results=5
            )
            
            if not results:
                yield f"data: {json.dumps({'token': 'No relevant information found.'})}\n\n"
                yield "data: [DONE]\n\n"
                return
            
            # Generate answer
            answer, confidence = llm_service.answer_question(question, results)
            
            # Stream answer word by word
            words = answer.split()
            for word in words:
                yield f"data: {json.dumps({'token': word + ' '})}\n\n"
                await asyncio.sleep(0.05)  # Simulate streaming delay
            
            # Send citations
            citations = []
            for result in results[:3]:
                metadata = result['metadata']
                citations.append({
                    'document_id': metadata['document_id'],
                    'page': metadata.get('page'),
                    'text_snippet': result['text'][:200]
                })
            
            yield f"data: {json.dumps({'citations': citations, 'confidence': confidence})}\n\n"
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream"
    )


@app.post("/audit", response_model=AuditResponse, tags=["Risk Auditing"])
async def audit_document(
    document_id: str,
    webhook_url: Optional[str] = None,
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """
    Audit a contract for risky clauses.
    
    Detects:
    - Auto-renewal with short notice periods
    - Unlimited liability
    - Broad indemnification
    - Unilateral termination rights
    - And more...
    
    Returns findings with severity, evidence, and recommendations.
    """
    # Retrieve document
    doc = db.get_document(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    
    try:
        logger.info(f"Auditing document {document_id}...")
        
        # Run risk audit
        audit_result = risk_auditor.audit_document(doc['text_content'], document_id)
        
        # Save to database
        findings_dict = [f.model_dump() for f in audit_result['findings']]
        db.save_audit_results(document_id, findings_dict, audit_result['risk_score'])
        
        # Send webhook if requested
        if webhook_url:
            background_tasks.add_task(
                webhook_service.send_event,
                webhook_url,
                "audit_complete",
                document_id,
                {
                    'risk_score': audit_result['risk_score'],
                    'findings_count': len(audit_result['findings']),
                    'summary': audit_result['summary']
                }
            )
        
        logger.info(f"Audit complete for {document_id}: {audit_result['risk_score']:.1f}/100")
        
        return AuditResponse(
            document_id=document_id,
            findings=audit_result['findings'],
            risk_score=audit_result['risk_score'],
            summary=audit_result['summary']
        )
        
    except Exception as e:
        logger.error(f"Audit error for {document_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Audit failed: {str(e)}")


@app.post("/webhook/events", tags=["Webhooks"])
async def receive_webhook(event: dict):
    """
    Example webhook receiver endpoint.
    
    In production, this would be implemented by the consumer.
    This is just a demonstration endpoint that logs received events.
    """
    logger.info(f"Received webhook event: {event}")
    return {"status": "received", "event": event}


@app.get("/healthz", response_model=HealthResponse, tags=["Admin"])
async def health_check():
    """
    Health check endpoint.
    
    Returns service status and version.
    """
    return HealthResponse(
        status="healthy",
        timestamp=datetime.utcnow(),
        version="1.0.0"
    )


@app.get("/metrics", response_model=MetricsResponse, tags=["Admin"])
async def get_metrics():
    """
    Get API usage metrics.
    
    Returns:
    - Documents ingested
    - Total pages processed
    - Questions answered
    - Audits performed
    - Uptime
    """
    metrics = db.get_metrics()
    
    # Calculate total pages
    docs = db.get_all_documents()
    total_pages = sum(doc.get('page_count', 0) for doc in docs)
    
    uptime = time.time() - STARTUP_TIME
    
    return MetricsResponse(
        documents_ingested=metrics.get('documents_ingested', 0),
        total_pages_processed=total_pages,
        questions_answered=metrics.get('questions_answered', 0),
        audits_performed=metrics.get('audits_performed', 0),
        uptime_seconds=uptime
    )


@app.get("/", tags=["Admin"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Contract Intelligence API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/healthz",
        "metrics": "/metrics"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)
