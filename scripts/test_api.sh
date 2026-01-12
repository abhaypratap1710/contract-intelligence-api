#!/bin/bash

# Script to test the API endpoints with sample contracts

API_URL="http://localhost:8000"

echo "Testing Contract Intelligence API"
echo "=================================="
echo ""

# Test health
echo "1. Testing health endpoint..."
curl -s "${API_URL}/healthz" | python3 -m json.tool
echo ""

# Test metrics
echo "2. Testing metrics endpoint..."
curl -s "${API_URL}/metrics" | python3 -m json.tool
echo ""

# Ingest sample contracts
echo "3. Ingesting sample contracts..."
RESPONSE=$(curl -s -X POST "${API_URL}/ingest" \
  -F "files=@sample_contracts/sample_nda.pdf" \
  -F "files=@sample_contracts/sample_msa.pdf")

echo "$RESPONSE" | python3 -m json.tool

# Extract document IDs
DOC_ID_1=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['document_ids'][0])" 2>/dev/null || echo "")
DOC_ID_2=$(echo "$RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['document_ids'][1])" 2>/dev/null || echo "")

if [ -z "$DOC_ID_1" ]; then
    echo "Error: Failed to ingest documents"
    exit 1
fi

echo ""
echo "Document IDs: $DOC_ID_1, $DOC_ID_2"
echo ""

# Extract fields from first document
echo "4. Extracting fields from first document..."
curl -s -X POST "${API_URL}/extract?document_id=${DOC_ID_1}" | python3 -m json.tool
echo ""

# Ask a question
echo "5. Asking a question..."
curl -s -X POST "${API_URL}/ask" \
  -H "Content-Type: application/json" \
  -d "{\"question\": \"What is the governing law?\", \"document_ids\": [\"${DOC_ID_1}\"]}" | python3 -m json.tool
echo ""

# Audit document
echo "6. Auditing document for risks..."
curl -s -X POST "${API_URL}/audit?document_id=${DOC_ID_1}" | python3 -m json.tool
echo ""

echo "=================================="
echo "✅ API tests complete!"
