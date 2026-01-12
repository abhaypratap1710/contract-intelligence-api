#!/bin/bash
# Complete setup and verification script

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Contract Intelligence API - Complete Setup            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Docker
echo "🔍 Checking prerequisites..."
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker first."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose not found. Please install Docker Compose first."
    exit 1
fi

echo "✅ Docker found: $(docker --version)"
echo "✅ Docker Compose found: $(docker-compose --version)"
echo ""

# Create .env if needed
if [ ! -f .env ]; then
    echo "📝 Creating .env file..."
    cp .env.example .env
    echo "✅ .env created (you can add OpenAI key later)"
else
    echo "✅ .env already exists"
fi
echo ""

# Generate sample contracts
echo "📄 Generating sample contracts..."
if command -v python3 &> /dev/null; then
    pip3 install -q reportlab 2>/dev/null || true
    python3 scripts/generate_sample_contracts.py
else
    echo "⚠️  Python3 not found, skipping contract generation"
    echo "   You can generate them later with: python3 scripts/generate_sample_contracts.py"
fi
echo ""

# Build Docker image
echo "🔨 Building Docker image..."
docker-compose build
echo "✅ Build complete"
echo ""

# Start services
echo "🚀 Starting Contract Intelligence API..."
docker-compose up -d
echo ""

# Wait for API to be ready
echo "⏳ Waiting for API to be ready..."
for i in {1..30}; do
    if curl -s http://localhost:8000/healthz > /dev/null 2>&1; then
        echo "✅ API is ready!"
        break
    fi
    sleep 1
    echo -n "."
done
echo ""
echo ""

# Test health endpoint
echo "🏥 Testing health endpoint..."
HEALTH=$(curl -s http://localhost:8000/healthz)
echo "$HEALTH" | python3 -m json.tool 2>/dev/null || echo "$HEALTH"
echo ""

# Summary
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                    ✅ Setup Complete!                      ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "📊 API Endpoints:"
echo "   • Documentation:  http://localhost:8000/docs"
echo "   • Health Check:   http://localhost:8000/healthz"
echo "   • Metrics:        http://localhost:8000/metrics"
echo ""
echo "🎯 Next Steps:"
echo "   1. View interactive docs:  open http://localhost:8000/docs"
echo "   2. Run demo script:        python3 demo.py"
echo "   3. Read quick start:       cat QUICKSTART.md"
echo "   4. Check logs:             docker-compose logs -f"
echo ""
echo "🛑 To stop:"
echo "   docker-compose down"
echo ""
echo "📚 Documentation:"
echo "   • START_HERE.md      - Overview and quick start"
echo "   • README.md          - Complete user guide"
echo "   • EXAMPLES.md        - API usage examples"
echo "   • PRODUCTION.md      - Production deployment"
echo ""
echo "Happy contract analyzing! 🎉"
