# Production Deployment Guide

Guide for deploying the Contract Intelligence API to production.

## ⚠️ Pre-Production Checklist

Before deploying to production, implement these critical features:

### Security
- [ ] Add authentication (API keys, OAuth 2.0, or JWT)
- [ ] Implement rate limiting
- [ ] Enable HTTPS/TLS
- [ ] Add input validation and sanitization
- [ ] Implement CORS restrictions (don't use `allow_origins=["*"]`)
- [ ] Add request size limits
- [ ] Implement API key rotation
- [ ] Add audit logging
- [ ] Secure environment variables
- [ ] Implement file upload restrictions (size, type)

### Scalability
- [ ] Replace SQLite with PostgreSQL
- [ ] Add Redis for caching
- [ ] Use production vector database (Pinecone, Weaviate, Qdrant)
- [ ] Implement database connection pooling
- [ ] Add load balancing
- [ ] Implement horizontal scaling
- [ ] Add queue system for async tasks (Celery, RQ)
- [ ] Optimize PDF processing for large files

### Monitoring & Observability
- [ ] Add structured logging
- [ ] Implement metrics collection (Prometheus)
- [ ] Add distributed tracing (Jaeger, OpenTelemetry)
- [ ] Set up error tracking (Sentry)
- [ ] Add health checks for dependencies
- [ ] Implement alerting
- [ ] Add performance monitoring

### Reliability
- [ ] Implement backup strategy
- [ ] Add disaster recovery plan
- [ ] Implement circuit breakers
- [ ] Add retry logic with exponential backoff
- [ ] Implement graceful degradation
- [ ] Add request timeouts
- [ ] Implement data validation

### Compliance & Privacy
- [ ] Add data encryption at rest
- [ ] Implement data retention policies
- [ ] Add GDPR compliance features
- [ ] Implement data anonymization
- [ ] Add privacy policy endpoints
- [ ] Implement user consent management

---

## Architecture Upgrades

### Current (Development)
```
FastAPI → SQLite → ChromaDB (local)
```

### Production (Recommended)
```
                ┌─────────────┐
                │   Nginx     │ (SSL, rate limiting)
                └──────┬──────┘
                       │
                ┌──────▼──────┐
                │  Load       │
                │  Balancer   │
                └──────┬──────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
   ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
   │ FastAPI │   │ FastAPI │   │ FastAPI │
   └────┬────┘   └────┬────┘   └────┬────┘
        │              │              │
        └──────────────┼──────────────┘
                       │
        ┌──────────────┼──────────────┐
        │              │              │
   ┌────▼────┐   ┌────▼────┐   ┌────▼────┐
   │PostgreSQL  │   Redis   │   │ Pinecone│
   └─────────┘   └─────────┘   └─────────┘
```

---

## Deployment Options

### Option 1: Docker Compose (Single Server)

**Pros**: Simple, good for small-medium deployments
**Cons**: Limited scalability, single point of failure

```yaml
# docker-compose.prod.yml
version: '3.8'

services:
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api

  api:
    build: .
    environment:
      - DATABASE_URL=postgresql://user:pass@postgres:5432/contracts
      - REDIS_URL=redis://redis:6379
      - VECTOR_DB_URL=...
    depends_on:
      - postgres
      - redis

  postgres:
    image: postgres:15
    environment:
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

### Option 2: Kubernetes

**Pros**: Highly scalable, production-grade
**Cons**: Complex setup

```yaml
# k8s/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: contract-api
spec:
  replicas: 3
  selector:
    matchLabels:
      app: contract-api
  template:
    metadata:
      labels:
        app: contract-api
    spec:
      containers:
      - name: api
        image: contract-api:1.0.0
        ports:
        - containerPort: 8000
        env:
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: database-url
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "2000m"
        livenessProbe:
          httpGet:
            path: /healthz
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /healthz
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
```

### Option 3: Cloud Services

#### AWS
- **Compute**: ECS Fargate or EKS
- **Database**: RDS PostgreSQL
- **Cache**: ElastiCache Redis
- **Vector DB**: OpenSearch or Pinecone
- **Storage**: S3 for PDFs
- **Load Balancer**: ALB
- **Monitoring**: CloudWatch

#### GCP
- **Compute**: Cloud Run or GKE
- **Database**: Cloud SQL PostgreSQL
- **Cache**: Memorystore Redis
- **Vector DB**: Vertex AI Vector Search
- **Storage**: Cloud Storage
- **Load Balancer**: Cloud Load Balancing
- **Monitoring**: Cloud Monitoring

#### Azure
- **Compute**: Container Instances or AKS
- **Database**: Azure Database for PostgreSQL
- **Cache**: Azure Cache for Redis
- **Vector DB**: Azure Cognitive Search
- **Storage**: Blob Storage
- **Load Balancer**: Azure Load Balancer
- **Monitoring**: Azure Monitor

---

## Environment Configuration

### Production .env

```bash
# API
API_HOST=0.0.0.0
API_PORT=8000
LOG_LEVEL=INFO
ENV=production

# Database
DATABASE_URL=postgresql://user:password@postgres:5432/contracts
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=40

# Redis
REDIS_URL=redis://redis:6379/0
REDIS_MAX_CONNECTIONS=50

# Vector Database
VECTOR_DB_TYPE=pinecone
PINECONE_API_KEY=${PINECONE_API_KEY}
PINECONE_ENVIRONMENT=us-east-1-aws

# OpenAI
OPENAI_API_KEY=${OPENAI_API_KEY}
OPENAI_ORG_ID=${OPENAI_ORG_ID}

# Security
API_KEY_HEADER=X-API-Key
JWT_SECRET=${JWT_SECRET}
JWT_ALGORITHM=HS256
JWT_EXPIRATION=3600

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
RATE_LIMIT_PER_HOUR=1000

# Storage
S3_BUCKET=contract-uploads
S3_REGION=us-east-1
AWS_ACCESS_KEY_ID=${AWS_ACCESS_KEY_ID}
AWS_SECRET_ACCESS_KEY=${AWS_SECRET_ACCESS_KEY}

# Monitoring
SENTRY_DSN=${SENTRY_DSN}
PROMETHEUS_PORT=9090

# Workers
CELERY_BROKER_URL=redis://redis:6379/1
CELERY_RESULT_BACKEND=redis://redis:6379/2
WORKER_CONCURRENCY=4
```

---

## Security Hardening

### 1. Add API Key Authentication

```python
# app/auth.py
from fastapi import Security, HTTPException, status
from fastapi.security import APIKeyHeader

API_KEY_HEADER = APIKeyHeader(name="X-API-Key")

async def verify_api_key(api_key: str = Security(API_KEY_HEADER)):
    """Verify API key."""
    # In production, check against database or cache
    valid_keys = get_valid_api_keys()  # Implement this
    
    if api_key not in valid_keys:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    return api_key

# In main.py
from app.auth import verify_api_key

@app.post("/ingest", dependencies=[Security(verify_api_key)])
async def ingest_documents(...):
    ...
```

### 2. Add Rate Limiting

```python
# app/rate_limit.py
from fastapi import Request
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# In main.py
from app.rate_limit import limiter

app.state.limiter = limiter

@app.post("/ingest")
@limiter.limit("10/minute")
async def ingest_documents(request: Request, ...):
    ...
```

### 3. Add Input Validation

```python
# app/validators.py
from fastapi import UploadFile, HTTPException

MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_TYPES = {'application/pdf'}

async def validate_pdf(file: UploadFile):
    """Validate uploaded PDF."""
    # Check content type
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(400, "Only PDF files allowed")
    
    # Check file size
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(400, "File too large (max 50MB)")
    
    # Reset file pointer
    await file.seek(0)
    
    return file
```

---

## Database Migration

### Migrate from SQLite to PostgreSQL

```python
# app/database.py (production version)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import QueuePool

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True
)

SessionLocal = sessionmaker(bind=engine)
```

### Use Alembic for Migrations

```bash
# Install
pip install alembic

# Initialize
alembic init alembic

# Create migration
alembic revision --autogenerate -m "Initial migration"

# Apply
alembic upgrade head
```

---

## Monitoring Setup

### Prometheus Metrics

```python
# app/metrics.py
from prometheus_client import Counter, Histogram, Gauge

# Metrics
requests_total = Counter('api_requests_total', 'Total requests', ['method', 'endpoint'])
request_duration = Histogram('api_request_duration_seconds', 'Request duration')
documents_processed = Counter('documents_processed_total', 'Documents processed')
active_requests = Gauge('api_active_requests', 'Active requests')

# In main.py
from prometheus_client import make_asgi_app

metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)
```

### Structured Logging

```python
# app/logging.py
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            'timestamp': datetime.utcnow().isoformat(),
            'level': record.levelname,
            'message': record.getMessage(),
            'module': record.module,
            'function': record.funcName,
        }
        
        if record.exc_info:
            log_data['exception'] = self.formatException(record.exc_info)
        
        return json.dumps(log_data)

# Configure
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logging.basicConfig(level=logging.INFO, handlers=[handler])
```

---

## Backup Strategy

### Database Backups

```bash
#!/bin/bash
# scripts/backup_db.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/backups"
DB_NAME="contracts"

# Backup PostgreSQL
pg_dump $DATABASE_URL | gzip > "$BACKUP_DIR/db_$DATE.sql.gz"

# Upload to S3
aws s3 cp "$BACKUP_DIR/db_$DATE.sql.gz" s3://backups/

# Keep only last 30 days
find $BACKUP_DIR -mtime +30 -delete
```

### Automated Backups

```yaml
# k8s/cronjob.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: database-backup
spec:
  schedule: "0 2 * * *"  # Daily at 2 AM
  jobTemplate:
    spec:
      template:
        spec:
          containers:
          - name: backup
            image: postgres:15
            command:
            - /bin/bash
            - /scripts/backup_db.sh
```

---

## Performance Optimization

### Caching Strategy

```python
# app/cache.py
import redis
import json

redis_client = redis.from_url(os.getenv("REDIS_URL"))

def cache_result(key: str, data: dict, ttl: int = 3600):
    """Cache result with TTL."""
    redis_client.setex(key, ttl, json.dumps(data))

def get_cached(key: str):
    """Get cached result."""
    data = redis_client.get(key)
    return json.loads(data) if data else None

# Usage
@app.post("/extract")
async def extract_fields(document_id: str):
    cache_key = f"extract:{document_id}"
    
    # Check cache
    cached = get_cached(cache_key)
    if cached:
        return cached
    
    # Extract
    result = llm_service.extract_fields(...)
    
    # Cache
    cache_result(cache_key, result)
    
    return result
```

### Async Processing

```python
# app/tasks.py
from celery import Celery

celery_app = Celery('tasks', broker=os.getenv('CELERY_BROKER_URL'))

@celery_app.task
def process_document_async(document_id: str):
    """Process document asynchronously."""
    # Extract fields
    fields = llm_service.extract_fields(...)
    db.save_extracted_fields(document_id, fields)
    
    # Run audit
    audit = risk_auditor.audit_document(...)
    db.save_audit_results(document_id, audit)
    
    # Send webhook
    webhook_service.send_event(...)

# In main.py
@app.post("/ingest")
async def ingest_documents(...):
    # ... ingest logic ...
    
    # Queue async processing
    process_document_async.delay(document_id)
    
    return {"status": "processing", "document_id": document_id}
```

---

## CI/CD Pipeline

### GitHub Actions Example

```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run tests
        run: |
          docker-compose -f docker-compose.test.yml up --abort-on-container-exit
  
  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Build Docker image
        run: |
          docker build -t contract-api:${{ github.sha }} .
      - name: Push to registry
        run: |
          docker push contract-api:${{ github.sha }}
  
  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to ECS
        run: |
          aws ecs update-service --cluster prod --service contract-api --force-new-deployment
```

---

## Cost Optimization

### Estimated Monthly Costs (AWS)

| Service | Configuration | Cost/Month |
|---------|--------------|------------|
| ECS Fargate | 3 tasks, 2 vCPU, 4GB | ~$200 |
| RDS PostgreSQL | db.t3.medium | ~$80 |
| ElastiCache | cache.t3.small | ~$30 |
| ALB | Standard | ~$25 |
| S3 | 100GB storage | ~$3 |
| OpenAI API | 1M tokens/month | ~$20 |
| **Total** | | **~$358/month** |

### Cost Optimization Tips

1. Use spot instances for non-critical workloads
2. Implement request caching to reduce LLM calls
3. Use S3 lifecycle policies for old documents
4. Right-size database instances
5. Enable CloudWatch cost alerts

---

## Compliance

### GDPR Compliance

```python
# app/gdpr.py

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str, user_id: str):
    """Delete document (right to erasure)."""
    # Delete from vector store
    vector_store.delete_document(document_id)
    
    # Delete from database
    db.delete_document(document_id)
    
    # Delete PDF file
    file_path = settings.upload_dir / f"{document_id}.pdf"
    file_path.unlink(missing_ok=True)
    
    # Log deletion
    audit_log.log_deletion(user_id, document_id)
    
    return {"status": "deleted"}

@app.get("/documents/{document_id}/export")
async def export_data(document_id: str):
    """Export data (right to data portability)."""
    doc = db.get_document(document_id)
    fields = db.get_extracted_fields(document_id)
    audit = db.get_latest_audit(document_id)
    
    return {
        "document": doc,
        "extracted_fields": fields,
        "audit": audit
    }
```

---

## Support & Maintenance

### Monitoring Checklist
- [ ] Set up uptime monitoring (UptimeRobot, Pingdom)
- [ ] Configure error alerting (PagerDuty, Opsgenie)
- [ ] Set up log aggregation (ELK, Datadog)
- [ ] Monitor API latency and error rates
- [ ] Track resource utilization

### Maintenance Schedule
- **Daily**: Check error rates, review logs
- **Weekly**: Review performance metrics, update dependencies
- **Monthly**: Security patches, capacity planning
- **Quarterly**: Disaster recovery drills, security audits

---

## Conclusion

This guide covers the essentials for production deployment. Adapt based on your specific requirements:

- **Small deployment** (~100 req/day): Single Docker Compose server
- **Medium deployment** (~10K req/day): Multiple containers + managed services
- **Large deployment** (~1M req/day): Kubernetes + distributed architecture

Always prioritize:
1. Security
2. Reliability
3. Performance
4. Cost efficiency

For questions or issues, refer to the [README.md](README.md) and [EXAMPLES.md](EXAMPLES.md).
