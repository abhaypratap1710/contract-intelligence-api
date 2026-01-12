#!/usr/bin/env python3
"""
Quick demo script showing all API capabilities.
Requires: requests
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"


def print_section(title):
    """Print a formatted section header."""
    print(f"\n{'='*70}")
    print(f"  {title}")
    print('='*70)


def print_json(data):
    """Pretty print JSON data."""
    print(json.dumps(data, indent=2))


def main():
    print("\n🚀 Contract Intelligence API Demo")
    print("=" * 70)
    
    # 1. Health Check
    print_section("1. Health Check")
    response = requests.get(f"{BASE_URL}/healthz")
    print_json(response.json())
    
    # 2. Ingest Documents
    print_section("2. Ingesting Sample Contracts")
    
    files = []
    sample_dir = Path("sample_contracts")
    
    if not sample_dir.exists():
        print("❌ sample_contracts directory not found!")
        print("   Run: python3 scripts/generate_sample_contracts.py")
        return
    
    for pdf_file in sample_dir.glob("*.pdf"):
        files.append(('files', (pdf_file.name, open(pdf_file, 'rb'), 'application/pdf')))
    
    if not files:
        print("❌ No PDF files found in sample_contracts/")
        return
    
    print(f"Uploading {len(files)} contracts...")
    response = requests.post(f"{BASE_URL}/ingest", files=files)
    
    # Close file handles
    for _, (_, f, _) in files:
        f.close()
    
    ingest_result = response.json()
    print_json(ingest_result)
    
    document_ids = ingest_result['document_ids']
    if not document_ids:
        print("❌ No documents were ingested")
        return
    
    doc_id = document_ids[0]
    print(f"\n✓ Using document ID: {doc_id}")
    
    # 3. Extract Fields
    print_section("3. Extracting Structured Fields")
    print("This may take a few seconds...")
    
    response = requests.post(f"{BASE_URL}/extract", params={"document_id": doc_id})
    extracted = response.json()
    print_json(extracted)
    
    # 4. Ask Questions
    print_section("4. Question Answering (RAG)")
    
    questions = [
        "What is the governing law?",
        "What are the payment terms?",
        "Who are the parties to this agreement?",
        "What is the termination clause?"
    ]
    
    for i, question in enumerate(questions, 1):
        print(f"\n{i}. Q: {question}")
        response = requests.post(
            f"{BASE_URL}/ask",
            json={"question": question, "document_ids": [doc_id]}
        )
        result = response.json()
        print(f"   A: {result['answer']}")
        print(f"   Confidence: {result.get('confidence', 0):.2f}")
        if result['citations']:
            print(f"   Citations: {len(result['citations'])} found")
    
    # 5. Risk Audit
    print_section("5. Risk Auditing")
    print("Scanning for risky clauses...")
    
    response = requests.post(f"{BASE_URL}/audit", params={"document_id": doc_id})
    audit = response.json()
    
    print(f"\n📊 Risk Score: {audit['risk_score']:.1f}/100")
    print(f"📋 Summary: {audit['summary']}\n")
    
    if audit['findings']:
        print(f"Found {len(audit['findings'])} risk indicator(s):\n")
        for i, finding in enumerate(audit['findings'], 1):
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
            print(f"   Evidence: {finding['evidence'][:100]}...")
            print(f"   💡 Recommendation: {finding.get('recommendation', 'N/A')}")
            print()
    else:
        print("✅ No significant risks detected")
    
    # 6. Streaming Example
    print_section("6. Streaming Response (SSE)")
    print("Question: What is the effective date?")
    print("Answer: ", end='', flush=True)
    
    try:
        response = requests.get(
            f"{BASE_URL}/ask/stream",
            params={"question": "What is the effective date?", "document_ids": doc_id},
            stream=True
        )
        
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data_str = line[6:]  # Remove 'data: ' prefix
                    if data_str == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        if 'token' in data:
                            print(data['token'], end='', flush=True)
                    except json.JSONDecodeError:
                        pass
        print()  # New line after streaming
    except Exception as e:
        print(f"Streaming not available: {e}")
    
    # 7. Metrics
    print_section("7. API Metrics")
    response = requests.get(f"{BASE_URL}/metrics")
    metrics = response.json()
    print_json(metrics)
    
    print_section("Demo Complete! 🎉")
    print("\n💡 Next Steps:")
    print("   - Explore Swagger UI: http://localhost:8000/docs")
    print("   - Try your own PDFs with: curl -X POST http://localhost:8000/ingest -F 'files=@your.pdf'")
    print("   - Check the README.md for full API documentation")
    print()


if __name__ == "__main__":
    try:
        main()
    except requests.exceptions.ConnectionError:
        print("\n❌ Error: Could not connect to API")
        print("   Make sure the API is running: ./scripts/start.sh")
        print("   Or: make start")
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted")
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
