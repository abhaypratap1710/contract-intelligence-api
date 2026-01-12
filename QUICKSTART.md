# 🚀 Quick Start Guide

Get the Contract Intelligence API running in under 5 minutes!

## Step 1: Generate Sample Contracts

```bash
# Install reportlab (only needed once)
pip3 install reportlab

# Generate sample PDFs
python3 scripts/generate_sample_contracts.py
```

You should see:
```
✓ Created sample_contracts/sample_nda.pdf
✓ Created sample_contracts/sample_msa.pdf
✓ Created sample_contracts/sample_saas.pdf
```

## Step 2: Build & Start the API

```bash
# Option A: Using Make (recommended)
make build
make start

# Option B: Using scripts
./scripts/build.sh
./scripts/start.sh

# Option C: Using docker-compose directly
docker-compose up --build -d
```

Wait for the message:
```
✅ API is running!
📝 Swagger Docs:  http://localhost:8000/docs
```

## Step 3: Test It!

### Option A: Automated Demo (Best for first-time)

```bash
# Install requests library
pip3 install requests

# Run interactive demo
python3 demo.py
```

This will:
- ✅ Check health
- 📄 Ingest all sample contracts
- 🔍 Extract structured fields
- 💬 Answer questions via RAG
- ⚠️ Run risk audit
- 📊 Show metrics

### Option B: Manual Testing

```bash
# 1. Health check
curl http://localhost:8000/healthz

# 2. Ingest a contract
curl -X POST http://localhost:8000/ingest \
  -F "files=@sample_contracts/sample_nda.pdf"

# Save the document_id from the response, then:

# 3. Extract fields
curl -X POST "http://localhost:8000/extract?document_id=YOUR_DOC_ID"

# 4. Ask a question
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the governing law?"}'

# 5. Run risk audit
curl -X POST "http://localhost:8000/audit?document_id=YOUR_DOC_ID"
```

### Option C: Use Swagger UI

Open http://localhost:8000/docs in your browser for interactive API testing!

## Step 4: (Optional) Add Gemini Key for Better Extraction

```bash
# Edit .env file
nano .env

# Add your key:
GEMINI_API_KEY=your-key-here

# Restart
make restart
```

Without Gemini, the API uses rule-based extraction (works well for standard contracts).

## Common Commands

```bash
# View logs
make logs
# or
docker-compose logs -f

# Stop API
make stop

# Restart
make restart

# Clean everything
make clean

# Run automated tests
make test
```

## What You Get

### Endpoints

| Endpoint | Description |
|----------|-------------|
| `POST /ingest` | Upload PDFs |
| `POST /extract` | Extract structured fields |
| `POST /ask` | Question answering (RAG) |
| `GET /ask/stream` | Streaming Q&A (SSE) |
| `POST /audit` | Risk auditing |
| `GET /healthz` | Health check |
| `GET /metrics` | Usage stats |
| `GET /docs` | Swagger UI |

### Sample Contracts Included

1. **NDA** - Non-Disclosure Agreement
   - 🚨 Risk: Auto-renewal with only 15-day notice
   - 💰 Liability cap: $100,000 USD

2. **MSA** - Master Services Agreement  
   - ⚠️ Complex service terms
   - 📋 Multiple risk indicators

3. **SaaS** - Software as a Service
   - ⚠️ Unlimited liability clause
   - 💵 Price increase rights

## Architecture Overview

```
FastAPI (REST API)
  ├── PyMuPDF (PDF extraction)
  ├── ChromaDB (vector search)
  ├── OpenAI/Rules (extraction & Q&A)
  ├── SQLite (metadata storage)
  └── Pattern Matcher (risk auditing)
```

## Troubleshooting

**Port 8000 already in use?**
```bash
# Edit docker-compose.yml, change ports to "8001:8000"
```

**Can't connect?**
```bash
# Check if running
docker ps

# Check logs
docker-compose logs api

# Restart
make restart
```

**Permission denied on scripts?**
```bash
chmod +x scripts/*.sh demo.py
```

## Next Steps

1. ✅ Try the interactive demo: `python3 demo.py`
2. 📚 Read the full [README.md](README.md)
3. 🔍 Explore Swagger UI: http://localhost:8000/docs
4. 📄 Upload your own contracts
5. 🚀 Customize for production use

## Support

- **Logs**: `make logs` or `docker-compose logs -f`
- **Health**: http://localhost:8000/healthz
- **Metrics**: http://localhost:8000/metrics
- **Docs**: http://localhost:8000/docs

---

**Ready to analyze contracts! 🎉**
