#!/bin/bash
set -e

echo "Building Contract Intelligence API..."

# Build Docker image
docker-compose build

echo "Build complete!"
echo ""
echo "To start the API, run: ./scripts/start.sh"
