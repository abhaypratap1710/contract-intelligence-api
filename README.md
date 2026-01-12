# Contract Intelligence API

A production-grade API for contract analysis, field extraction, question answering (RAG), and risk auditing. Built with FastAPI, runs locally via Docker.

## 🚀 Features

### Core Capabilities

1. **📄 Document Ingestion** (`POST /ingest`)
   - Upload one or more PDF contracts
   - Automatic text extraction and chunking
   - Vector embedding for semantic search
   - Returns document IDs for downstream processing

2. **🔍 Field Extraction** (`POST /extract`)
   - Extracts structured fields from contracts:
     - Parties, effective date, term, governing law
     - Payment terms, termination clauses, auto-renewal
     - Confidentiality, indemnity, liability caps
     - Signatories with names and titles
   - Uses Google Gemini (if available) or rule-based extraction
   - Supports webhook notifications

3. **💬 Question Answering** (`POST /ask`, `GET /ask/stream`)
   - RAG-based question answering grounded in your contracts
   - Returns answers with citations (document ID, page, char ranges)
   - Streaming support via Server-Sent Events (SSE)
   - Filter by specific documents

4. **⚠️ Risk Auditing** (`POST /audit`)
   - Detects risky contract clauses:
     - Auto-renewal with short notice periods (<30 days)
     - Unlimited liability exposure
     - Broad indemnification clauses
     - Unilateral termination rights
     - Perpetual confidentiality obligations
     - IP assignment issues
     - Unrestricted price increases
   - Returns severity (low/medium/high/critical), evidence, recommendations
   - Calculates overall risk score (0-100)

5. **🔔 Webhooks** (`POST /webhook/events`)
   - Async webhook notifications for long-running tasks
   - Events: `extraction_complete`, `audit_complete`
   - Configurable timeout and retry logic

6. **📊 Admin Endpoints**
   - `GET /healthz` - Health check
   - `GET /metrics` - Usage statistics
   - `GET /docs` - Interactive Swagger UI
   - `GET /redoc` - ReDoc documentation

## 🏗️ Architecture

```
┌─────────────┐
│   FastAPI   │  ← REST API with OpenAPI docs
└──────┬──────┘
       │
       ├─────► PDF Processor (PyMuPDF)
       │       └─ Text extraction, chunking
       │
       ├─────► Vector Store (ChromaDB)
       │       └─ Semantic search, embeddings
       │
       ├─────► LLM Service (OpenAI/Rules)
       │       └─ Field extraction, Q&A
       │
       ├─────► Risk Auditor
       │       └─ Pattern matching, risk scoring
       │
       ├─────► Database (SQLite)
       │       └─ Metadata, results, metrics
       │
       └─────► Webhook Service
               └─ Async notifications
```

## 📋 Prerequisites

- Docker and Docker Compose
- (Optional) OpenAI API key for GPT-powered extraction

## 🚀 Quick Start

### 1. Clone and Setup

```bash
cd test1
cp .env.example .env
```

### 2. Configure (Optional)

Edit `.env` to add your Google Gemini API key:

```bash
GEMINI_API_KEY=your-api-key-here
```

**Note:** The API works without Gemini - it will use rule-based extraction as fallback.

### 3. Build and Start

```bash
chmod +x scripts/*.sh
./scripts/build.sh
./scripts/start.sh
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **Health**: http://localhost:8000/healthz

### 4. Generate Sample Contracts

```bash
# Install reportlab (optional - only needed to generate PDFs)
pip install reportlab

# Generate sample PDFs
python3 scripts/generate_sample_contracts.py
```

This creates 3 sample contracts:
- `sample_contracts/sample_nda.pdf` - Non-Disclosure Agreement
- `sample_contracts/sample_msa.pdf` - Master Services Agreement  
- `sample_contracts/sample_saas.pdf` - SaaS Agreement

### 5. Test the API

```bash
chmod +x scripts/test_api.sh
./scripts/test_api.sh
```

Or test manually:

```bash
# Health check
curl http://localhost:8000/healthz

# Ingest documents
curl -X POST http://localhost:8000/ingest \
  -F "files=@sample_contracts/sample_nda.pdf" \
  -F "files=@sample_contracts/sample_msa.pdf"

# Extract fields (use document_id from ingest response)
curl -X POST "http://localhost:8000/extract?document_id=YOUR_DOC_ID"

# Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the governing law?", "document_ids": ["YOUR_DOC_ID"]}'

# Audit for risks
curl -X POST "http://localhost:8000/audit?document_id=YOUR_DOC_ID"

# Stream answer (SSE)
curl -N "http://localhost:8000/ask/stream?question=What%20is%20the%20term?"

# Get metrics
curl http://localhost:8000/metrics
```

## 📚 API Reference

### POST /ingest

Upload PDFs for processing.

**Request:**
```bash
curl -X POST http://localhost:8000/ingest \
  -F "files=@contract1.pdf" \
  -F "files=@contract2.pdf"
```

**Response:**
```json
{
  "document_ids": ["abc123...", "def456..."],
  "metadata": [
    {
      "document_id": "abc123...",
      "filename": "contract1.pdf",
      "upload_time": "2024-01-15T10:30:00",
      "page_count": 5,
      "file_size": 102400
    }
  ]
}
```

### POST /extract

Extract structured fields.

**Request:**
```bash
curl -X POST "http://localhost:8000/extract?document_id=abc123&webhook_url=https://example.com/webhook"
```

**Response:**
```json
{
  "document_id": "abc123",
  "parties": [
    {"name": "TechCorp Inc.", "role": "Disclosing Party"},
    {"name": "InnovateLabs LLC", "role": "Receiving Party"}
  ],
  "effective_date": "January 15, 2024",
  "term": "5 years",
  "governing_law": "State of Delaware",
  "payment_terms": null,
  "termination": "30 days written notice",
  "auto_renewal": "automatically renew for successive one-year terms unless 15 days notice",
  "confidentiality": "7 years following termination",
  "indemnity": "indemnify, defend, and hold harmless",
  "liability_cap": {
    "amount": 100000,
    "currency": "USD",
    "description": "liability cap of $100,000"
  },
  "signatories": [
    {"name": "John Smith", "title": "Chief Executive Officer"},
    {"name": "Sarah Johnson", "title": "Managing Director"}
  ]
}
```

### POST /ask

Ask questions about contracts.

**Request:**
```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the payment terms?",
    "document_ids": ["abc123"]
  }'
```

**Response:**
```json
{
  "answer": "The payment terms specify that invoices are due within 30 days of receipt. Late payments accrue interest at 1.5% per month.",
  "citations": [
    {
      "document_id": "abc123",
      "page": 3,
      "text_snippet": "Client shall pay Provider... invoices are due within 30 days...",
      "char_start": 1250,
      "char_end": 1450
    }
  ],
  "confidence": 0.85
}
```

### GET /ask/stream

Stream answers via SSE.

**Request:**
```bash
curl -N "http://localhost:8000/ask/stream?question=What%20is%20the%20term%3F&document_ids=abc123"
```

**Response** (streaming):
```
data: {"token": "The "}
data: {"token": "contract "}
data: {"token": "term "}
data: {"token": "is "}
data: {"token": "5 "}
data: {"token": "years. "}
data: {"citations": [...], "confidence": 0.8}
data: [DONE]
```

### POST /audit

Audit for risky clauses.

**Request:**
```bash
curl -X POST "http://localhost:8000/audit?document_id=abc123"
```

**Response:**
```json
{
  "document_id": "abc123",
  "findings": [
    {
      "clause_type": "auto_renewal",
      "severity": "critical",
      "description": "Automatic renewal clause detected",
      "evidence": "...automatically renew for successive one-year terms unless 15 days notice...",
      "page": 1,
      "recommendation": "Review notice period - less than 30 days is risky"
    },
    {
      "clause_type": "broad_indemnity",
      "severity": "high",
      "description": "Broad indemnification clause",
      "evidence": "...indemnify, defend, and hold harmless from any and all claims...",
      "page": 2,
      "recommendation": "Limit indemnity to specific acts or omissions"
    }
  ],
  "risk_score": 75.5,
  "summary": "CRITICAL: 1 critical risk(s) and 1 high risk(s) detected. Immediate review recommended."
}
```

### GET /healthz

Health check.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00",
  "version": "1.0.0"
}
```

### GET /metrics

Usage metrics.

**Response:**
```json
{
  "documents_ingested": 42,
  "total_pages_processed": 318,
  "questions_answered": 156,
  "audits_performed": 38,
  "uptime_seconds": 86400
}
```

## 🔧 Configuration

Environment variables (`.env`):

```bash
# OpenAI (optional - falls back to rule-based extraction)
OPENAI_API_KEY=sk-...

# API settings
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO

# Storage (auto-created in Docker)
DATA_DIR=/app/data
UPLOAD_DIR=/app/data/uploads
DB_PATH=/app/data/contracts.db
CHROMA_PATH=/app/data/chroma

# Webhooks
WEBHOOK_TIMEOUT=10
```

## 📁 Project Structure

```
test1/
├── app/
│   ├── main.py              # FastAPI application & routes
│   ├── config.py            # Configuration management
│   ├── models.py            # Pydantic models
│   ├── database.py          # SQLite operations
│   ├── pdf_processor.py     # PDF text extraction
│   ├── vector_store.py      # ChromaDB vector operations
│   ├── llm_service.py       # LLM/rule-based extraction
│   ├── risk_auditor.py      # Risk detection logic
│   └── webhook_service.py   # Webhook notifications
├── scripts/
│   ├── build.sh             # Build Docker image
│   ├── start.sh             # Start services
│   ├── stop.sh              # Stop services
│   ├── test_api.sh          # Integration tests
│   └── generate_sample_contracts.py  # Generate test PDFs
├── sample_contracts/        # Sample PDFs (generated)
├── Dockerfile               # Container definition
├── docker-compose.yml       # Service orchestration
├── requirements.txt         # Python dependencies
└── README.md               # This file
```

## 🔐 Security Notes

- **Authentication**: Not implemented (add API keys, OAuth, or JWT for production)
- **Rate Limiting**: Not implemented (add middleware for production)
- **Input Validation**: Basic validation included
- **Data Privacy**: All data stays local (no external calls except OpenAI if configured)

## 🧪 Testing

```bash
# Run integration tests
./scripts/test_api.sh

# Manual testing via Swagger UI
open http://localhost:8000/docs

# Check logs
docker-compose logs -f

# Access container
docker-compose exec api bash
```

## 🐛 Troubleshooting

**Container won't start:**
```bash
docker-compose logs api
docker-compose down
docker-compose up --build
```

**Permission errors:**
```bash
chmod +x scripts/*.sh
```

**Port 8000 in use:**
```bash
# Edit docker-compose.yml, change ports to "8001:8000"
```

**Out of memory:**
```bash
# Reduce batch sizes or upgrade Docker memory limits
```

## 📊 Sample Contracts

The repository includes 3 sample contracts for testing:

1. **NDA (Non-Disclosure Agreement)**
   - Parties: TechCorp Inc. & InnovateLabs LLC
   - Term: 5 years, auto-renewal with 15-day notice
   - Liability cap: $100,000 USD

2. **MSA (Master Services Agreement)**
   - Parties: GlobalSoft Solutions Inc. & Enterprise Systems Corp.
   - Term: 2 years, auto-renewal with 90-day notice
   - Services: Software development & consulting

3. **SaaS Agreement**
   - Parties: CloudApps Inc. & Business Solutions Ltd.
   - Term: 12 months, auto-renewal with 60-day notice
   - Notable: Unlimited liability for data breaches

These PDFs are **synthetically generated** and contain no proprietary information.

## 🚀 Production Deployment

For production use, consider:

1. **Add authentication** (API keys, OAuth, JWT)
2. **Add rate limiting** (per user/IP)
3. **Use PostgreSQL** instead of SQLite
4. **Add Redis** for caching and queuing
5. **Use production vector DB** (Pinecone, Weaviate, or hosted Chroma)
6. **Add monitoring** (Prometheus, Grafana, Sentry)
7. **Enable HTTPS** (reverse proxy with nginx/traefik)
8. **Add backup strategy** for data directory
9. **Implement audit logging**
10. **Add multi-tenancy support**

## 🤝 Contributing

This is a demonstration project. For production use, add proper testing, error handling, and security measures.

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- **FastAPI** - Modern Python web framework
- **ChromaDB** - Vector database
- **PyMuPDF** - PDF processing
- **OpenAI** - LLM capabilities (optional)
- **Sentence Transformers** - Local embeddings

## 📞 Support

For issues or questions:
- Check the logs: `docker-compose logs -f`
- Review Swagger docs: http://localhost:8000/docs
- Check health: http://localhost:8000/healthz

---

**Built with ❤️ for contract intelligence**
