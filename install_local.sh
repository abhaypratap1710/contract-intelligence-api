#!/bin/bash
# Local installation and run script (without Docker)

set -e

echo "╔════════════════════════════════════════════════════════════╗"
echo "║   Contract Intelligence API - Local Setup                 ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found"
    exit 1
fi
echo "✅ Python 3 found: $(python3 --version)"

# Install pip if needed
if ! python3 -m pip --version &> /dev/null 2>&1; then
    echo "📦 Installing pip..."
    sudo apt-get update
    sudo apt-get install -y python3-pip python3-venv
fi
echo "✅ pip available"

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -q -r requirements.txt

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/uploads data/chroma

# Copy .env if needed
if [ ! -f .env ]; then
    cp .env.example .env
fi

# Generate sample contracts
echo "📄 Generating sample contracts..."
python3 scripts/generate_sample_contracts.py

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║               ✅ Setup Complete!                           ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""
echo "To start the API:"
echo "  source venv/bin/activate"
echo "  python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000"
echo ""
echo "Then visit: http://localhost:8000/docs"
echo ""
