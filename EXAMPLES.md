# API Usage Examples

Comprehensive examples for every endpoint in the Contract Intelligence API.

## Table of Contents
- [Health & Metrics](#health--metrics)
- [Document Ingestion](#document-ingestion)
- [Field Extraction](#field-extraction)
- [Question Answering](#question-answering)
- [Risk Auditing](#risk-auditing)
- [Webhooks](#webhooks)
- [Advanced Usage](#advanced-usage)

---

## Health & Metrics

### Check API Health

```bash
curl http://localhost:8000/healthz
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "version": "1.0.0"
}
```

### Get Usage Metrics

```bash
curl http://localhost:8000/metrics
```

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

---

## Document Ingestion

### Upload Single PDF

```bash
curl -X POST http://localhost:8000/ingest \
  -F "files=@contract.pdf"
```

### Upload Multiple PDFs

```bash
curl -X POST http://localhost:8000/ingest \
  -F "files=@contract1.pdf" \
  -F "files=@contract2.pdf" \
  -F "files=@contract3.pdf"
```

### Python Example

```python
import requests

url = "http://localhost:8000/ingest"
files = [
    ('files', ('nda.pdf', open('nda.pdf', 'rb'), 'application/pdf')),
    ('files', ('msa.pdf', open('msa.pdf', 'rb'), 'application/pdf'))
]

response = requests.post(url, files=files)
result = response.json()

# Extract document IDs
document_ids = result['document_ids']
print(f"Ingested {len(document_ids)} documents")
for doc_id, metadata in zip(document_ids, result['metadata']):
    print(f"  - {metadata['filename']}: {doc_id}")
```

### JavaScript (Node.js) Example

```javascript
const FormData = require('form-data');
const fs = require('fs');
const axios = require('axios');

const form = new FormData();
form.append('files', fs.createReadStream('contract.pdf'));

axios.post('http://localhost:8000/ingest', form, {
  headers: form.getHeaders()
})
.then(response => {
  console.log('Document IDs:', response.data.document_ids);
})
.catch(error => {
  console.error('Error:', error.response.data);
});
```

---

## Field Extraction

### Basic Extraction

```bash
# Replace YOUR_DOC_ID with actual document ID from ingestion
curl -X POST "http://localhost:8000/extract?document_id=YOUR_DOC_ID"
```

### Extraction with Webhook

```bash
curl -X POST "http://localhost:8000/extract?document_id=YOUR_DOC_ID&webhook_url=https://webhook.site/YOUR_ID"
```

### Python Example

```python
import requests

doc_id = "abc123def456"  # From ingestion
url = f"http://localhost:8000/extract"
params = {"document_id": doc_id}

response = requests.post(url, params=params)
fields = response.json()

# Access extracted fields
print(f"Parties: {fields['parties']}")
print(f"Effective Date: {fields['effective_date']}")
print(f"Term: {fields['term']}")
print(f"Governing Law: {fields['governing_law']}")

if fields['liability_cap']:
    cap = fields['liability_cap']
    print(f"Liability Cap: {cap['amount']} {cap['currency']}")

if fields['auto_renewal']:
    print(f"⚠️ Auto-Renewal: {fields['auto_renewal']}")
```

### Expected Response Structure

```json
{
  "document_id": "abc123def456",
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
    "amount": 100000.0,
    "currency": "USD",
    "description": "liability shall not exceed $100,000"
  },
  "signatories": [
    {"name": "John Smith", "title": "Chief Executive Officer"},
    {"name": "Sarah Johnson", "title": "Managing Director"}
  ]
}
```

---

## Question Answering

### Ask a Single Question

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What is the governing law?",
    "document_ids": ["YOUR_DOC_ID"]
  }'
```

### Ask Across All Documents

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{
    "question": "What are the payment terms?"
  }'
```

### Python Example

```python
import requests

def ask_question(question, doc_ids=None):
    url = "http://localhost:8000/ask"
    payload = {"question": question}
    if doc_ids:
        payload["document_ids"] = doc_ids
    
    response = requests.post(url, json=payload)
    result = response.json()
    
    print(f"\nQ: {question}")
    print(f"A: {result['answer']}")
    print(f"Confidence: {result['confidence']:.2%}")
    
    if result['citations']:
        print(f"\nCitations ({len(result['citations'])}):")
        for i, citation in enumerate(result['citations'], 1):
            print(f"  {i}. Doc: {citation['document_id']}, Page: {citation['page']}")
            print(f"     {citation['text_snippet'][:100]}...")
    
    return result

# Example usage
questions = [
    "What is the term of the agreement?",
    "Who are the parties?",
    "What are the termination conditions?",
    "Is there a liability cap?",
    "What is the renewal process?"
]

for q in questions:
    ask_question(q)
```

### Streaming Response (SSE)

```bash
curl -N "http://localhost:8000/ask/stream?question=What%20is%20the%20effective%20date?"
```

### Python Streaming Example

```python
import requests
import json

def ask_streaming(question, doc_ids=None):
    url = "http://localhost:8000/ask/stream"
    params = {"question": question}
    if doc_ids:
        params["document_ids"] = ",".join(doc_ids)
    
    response = requests.get(url, params=params, stream=True)
    
    print(f"\nQ: {question}")
    print("A: ", end='', flush=True)
    
    for line in response.iter_lines():
        if line:
            line = line.decode('utf-8')
            if line.startswith('data: '):
                data_str = line[6:]
                if data_str == '[DONE]':
                    break
                try:
                    data = json.loads(data_str)
                    if 'token' in data:
                        print(data['token'], end='', flush=True)
                    elif 'citations' in data:
                        print(f"\n\nCitations: {len(data['citations'])}")
                        print(f"Confidence: {data['confidence']:.2%}")
                except json.JSONDecodeError:
                    pass
    print()

# Example usage
ask_streaming("What are the payment terms?")
```

---

## Risk Auditing

### Basic Audit

```bash
curl -X POST "http://localhost:8000/audit?document_id=YOUR_DOC_ID"
```

### Audit with Webhook

```bash
curl -X POST "http://localhost:8000/audit?document_id=YOUR_DOC_ID&webhook_url=https://webhook.site/YOUR_ID"
```

### Python Example with Risk Analysis

```python
import requests
from collections import Counter

def audit_document(doc_id):
    url = "http://localhost:8000/audit"
    params = {"document_id": doc_id}
    
    response = requests.post(url, params=params)
    result = response.json()
    
    # Display risk score
    risk_score = result['risk_score']
    print(f"\n{'='*70}")
    print(f"RISK AUDIT REPORT")
    print(f"{'='*70}")
    print(f"\nDocument ID: {doc_id}")
    print(f"Risk Score: {risk_score:.1f}/100", end='')
    
    # Risk level indicator
    if risk_score >= 75:
        print(" 🔴 CRITICAL")
    elif risk_score >= 50:
        print(" 🟠 HIGH")
    elif risk_score >= 25:
        print(" 🟡 MEDIUM")
    else:
        print(" 🟢 LOW")
    
    print(f"\nSummary: {result['summary']}")
    
    # Findings breakdown
    findings = result['findings']
    if findings:
        print(f"\n{len(findings)} Risk Indicator(s) Found:\n")
        
        # Group by severity
        by_severity = Counter(f['severity'] for f in findings)
        print(f"  Critical: {by_severity['critical']}")
        print(f"  High:     {by_severity['high']}")
        print(f"  Medium:   {by_severity['medium']}")
        print(f"  Low:      {by_severity['low']}")
        
        # Detailed findings
        print(f"\nDetailed Findings:\n")
        for i, finding in enumerate(findings, 1):
            severity_emoji = {
                'low': '🟢',
                'medium': '🟡',
                'high': '🟠',
                'critical': '🔴'
            }
            emoji = severity_emoji.get(finding['severity'], '⚪')
            
            print(f"{i}. {emoji} [{finding['severity'].upper()}] {finding['description']}")
            print(f"   Type: {finding['clause_type']}")
            print(f"   Page: {finding.get('page', 'N/A')}")
            print(f"   Evidence: \"{finding['evidence'][:120]}...\"")
            print(f"   💡 {finding['recommendation']}")
            print()
    else:
        print("\n✅ No significant risk indicators detected")
    
    return result

# Example usage
doc_id = "abc123def456"
audit_document(doc_id)
```

### Batch Audit Multiple Documents

```python
import requests

def batch_audit(doc_ids):
    results = []
    
    for doc_id in doc_ids:
        response = requests.post(
            "http://localhost:8000/audit",
            params={"document_id": doc_id}
        )
        results.append(response.json())
    
    # Sort by risk score
    results.sort(key=lambda x: x['risk_score'], reverse=True)
    
    # Summary
    print("Batch Audit Results")
    print("="*70)
    for i, result in enumerate(results, 1):
        print(f"{i}. Doc {result['document_id'][:8]}... - Risk: {result['risk_score']:.1f}/100")
    
    return results

# Example
doc_ids = ["abc123", "def456", "ghi789"]
batch_audit(doc_ids)
```

---

## Webhooks

### Setting Up a Test Webhook

Use https://webhook.site to get a test webhook URL.

### Extraction with Webhook

```bash
curl -X POST "http://localhost:8000/extract?document_id=YOUR_DOC_ID&webhook_url=https://webhook.site/YOUR_UNIQUE_ID"
```

### Webhook Payload Structure

**extraction_complete event:**
```json
{
  "event_type": "extraction_complete",
  "document_id": "abc123def456",
  "timestamp": "2024-01-15T10:30:00.000Z",
  "data": {
    "parties": [...],
    "effective_date": "...",
    ...
  }
}
```

**audit_complete event:**
```json
{
  "event_type": "audit_complete",
  "document_id": "abc123def456",
  "timestamp": "2024-01-15T10:35:00.000Z",
  "data": {
    "risk_score": 75.5,
    "findings_count": 3,
    "summary": "CRITICAL: 1 critical risk(s)..."
  }
}
```

### Python Webhook Server Example

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/webhook/events', methods=['POST'])
def handle_webhook():
    event = request.json
    
    print(f"Received {event['event_type']} for {event['document_id']}")
    
    if event['event_type'] == 'extraction_complete':
        # Process extraction results
        print(f"Parties: {event['data'].get('parties')}")
    
    elif event['event_type'] == 'audit_complete':
        # Process audit results
        print(f"Risk Score: {event['data']['risk_score']}")
    
    return jsonify({"status": "received"}), 200

if __name__ == '__main__':
    app.run(port=5000)
```

---

## Advanced Usage

### Pipeline: Ingest → Extract → Ask → Audit

```python
import requests
import time

class ContractIntelligenceClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def ingest(self, pdf_paths):
        """Upload PDFs and return document IDs."""
        files = [
            ('files', (path.name, open(path, 'rb'), 'application/pdf'))
            for path in pdf_paths
        ]
        response = requests.post(f"{self.base_url}/ingest", files=files)
        return response.json()['document_ids']
    
    def extract(self, doc_id):
        """Extract structured fields."""
        response = requests.post(
            f"{self.base_url}/extract",
            params={"document_id": doc_id}
        )
        return response.json()
    
    def ask(self, question, doc_ids=None):
        """Ask a question."""
        payload = {"question": question}
        if doc_ids:
            payload["document_ids"] = doc_ids
        response = requests.post(f"{self.base_url}/ask", json=payload)
        return response.json()
    
    def audit(self, doc_id):
        """Run risk audit."""
        response = requests.post(
            f"{self.base_url}/audit",
            params={"document_id": doc_id}
        )
        return response.json()
    
    def full_analysis(self, pdf_path):
        """Run complete analysis pipeline."""
        print(f"Analyzing {pdf_path}...")
        
        # 1. Ingest
        doc_ids = self.ingest([pdf_path])
        doc_id = doc_ids[0]
        print(f"✓ Ingested: {doc_id}")
        
        # 2. Extract
        fields = self.extract(doc_id)
        print(f"✓ Extracted {len([f for f in fields.values() if f])} fields")
        
        # 3. Ask key questions
        questions = [
            "What is the term?",
            "What is the governing law?",
            "What are the termination conditions?"
        ]
        answers = {}
        for q in questions:
            result = self.ask(q, [doc_id])
            answers[q] = result['answer']
            print(f"✓ Answered: {q}")
        
        # 4. Audit
        audit_result = self.audit(doc_id)
        print(f"✓ Audited: Risk Score {audit_result['risk_score']:.1f}/100")
        
        return {
            'document_id': doc_id,
            'fields': fields,
            'qa': answers,
            'audit': audit_result
        }

# Usage
from pathlib import Path

client = ContractIntelligenceClient()
result = client.full_analysis(Path("contract.pdf"))

# Access results
print(f"\nParties: {result['fields']['parties']}")
print(f"Risk Score: {result['audit']['risk_score']}")
```

### Batch Processing

```python
import requests
from pathlib import Path
import concurrent.futures

def process_contract(pdf_path, base_url="http://localhost:8000"):
    """Process a single contract."""
    # Ingest
    with open(pdf_path, 'rb') as f:
        files = [('files', (pdf_path.name, f, 'application/pdf'))]
        response = requests.post(f"{base_url}/ingest", files=files)
        doc_id = response.json()['document_ids'][0]
    
    # Extract and audit in parallel
    extract_response = requests.post(
        f"{base_url}/extract",
        params={"document_id": doc_id}
    )
    audit_response = requests.post(
        f"{base_url}/audit",
        params={"document_id": doc_id}
    )
    
    return {
        'filename': pdf_path.name,
        'document_id': doc_id,
        'extraction': extract_response.json(),
        'audit': audit_response.json()
    }

# Process multiple contracts in parallel
contract_dir = Path("contracts")
pdf_files = list(contract_dir.glob("*.pdf"))

with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    results = list(executor.map(process_contract, pdf_files))

# Analyze results
print(f"Processed {len(results)} contracts")
high_risk = [r for r in results if r['audit']['risk_score'] > 70]
print(f"High risk contracts: {len(high_risk)}")
```

---

## Error Handling

```python
import requests

def safe_api_call(func):
    """Decorator for error handling."""
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except requests.exceptions.ConnectionError:
            print("❌ Error: Cannot connect to API. Is it running?")
        except requests.exceptions.Timeout:
            print("❌ Error: Request timed out")
        except requests.exceptions.HTTPError as e:
            print(f"❌ HTTP Error: {e.response.status_code}")
            print(f"   {e.response.json()}")
        except Exception as e:
            print(f"❌ Unexpected error: {e}")
    return wrapper

@safe_api_call
def ingest_with_retry(pdf_path, max_retries=3):
    """Ingest with retry logic."""
    for attempt in range(max_retries):
        try:
            with open(pdf_path, 'rb') as f:
                files = [('files', (pdf_path.name, f, 'application/pdf'))]
                response = requests.post(
                    "http://localhost:8000/ingest",
                    files=files,
                    timeout=60
                )
                response.raise_for_status()
                return response.json()
        except Exception as e:
            if attempt == max_retries - 1:
                raise
            print(f"Attempt {attempt + 1} failed, retrying...")
            time.sleep(2 ** attempt)  # Exponential backoff
```

---

## Performance Tips

1. **Batch ingestion**: Upload multiple PDFs in one request
2. **Parallel processing**: Use threading for independent operations
3. **Caching**: Extraction results are cached automatically
4. **Streaming**: Use `/ask/stream` for better UX on long answers
5. **Webhooks**: Use for long-running operations instead of polling

---

For more information, see the [README.md](README.md) and [QUICKSTART.md](QUICKSTART.md).
