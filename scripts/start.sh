#!/bin/bash
set -e

echo "Starting Contract Intelligence API..."

# Create .env if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo ""
    echo "⚠️  Please edit .env and add your OPENAI_API_KEY if you want to use GPT for extraction."
    echo "   The API will work with rule-based extraction if OpenAI key is not provided."
    echo ""
fi

# Start services
docker-compose up -d

echo ""
echo "✅ API is starting..."
echo ""
echo "📝 API Documentation: http://localhost:8000/docs"
echo "❤️  Health Check: http://localhost:8000/healthz"
echo "📊 Metrics: http://localhost:8000/metrics"
echo ""
echo "View logs: docker-compose logs -f"
echo "Stop API: docker-compose down"
