.PHONY: help build start stop restart logs test clean generate-contracts

help:
	@echo "Contract Intelligence API - Make Commands"
	@echo ""
	@echo "Setup & Run:"
	@echo "  make build              Build Docker images"
	@echo "  make start              Start the API"
	@echo "  make stop               Stop the API"
	@echo "  make restart            Restart the API"
	@echo "  make logs               View logs"
	@echo ""
	@echo "Testing:"
	@echo "  make generate-contracts Generate sample PDF contracts"
	@echo "  make test               Run API integration tests"
	@echo ""
	@echo "Maintenance:"
	@echo "  make clean              Remove containers and data"
	@echo "  make clean-all          Remove everything including images"
	@echo ""

build:
	@echo "🔨 Building Docker images..."
	docker-compose build
	@echo "✅ Build complete!"

start:
	@if [ ! -f .env ]; then \
		echo "📝 Creating .env from template..."; \
		cp .env.example .env; \
		echo "⚠️  Please edit .env and add your OPENAI_API_KEY if desired"; \
	fi
	@echo "🚀 Starting Contract Intelligence API..."
	docker-compose up -d
	@echo ""
	@echo "✅ API is running!"
	@echo ""
	@echo "📝 Swagger Docs:  http://localhost:8000/docs"
	@echo "❤️  Health Check:  http://localhost:8000/healthz"
	@echo "📊 Metrics:        http://localhost:8000/metrics"
	@echo ""
	@echo "View logs: make logs"
	@echo "Stop API: make stop"

stop:
	@echo "🛑 Stopping API..."
	docker-compose down
	@echo "✅ Stopped"

restart: stop start

logs:
	docker-compose logs -f

test:
	@echo "🧪 Running API tests..."
	@chmod +x scripts/test_api.sh
	@./scripts/test_api.sh

generate-contracts:
	@echo "📄 Generating sample contracts..."
	@python3 scripts/generate_sample_contracts.py
	@echo "✅ Sample contracts created in sample_contracts/"

clean:
	@echo "🧹 Cleaning up..."
	docker-compose down -v
	rm -rf data/
	@echo "✅ Clean complete"

clean-all: clean
	@echo "🧹 Removing images..."
	docker-compose down --rmi all
	@echo "✅ Everything removed"

dev:
	@echo "🔧 Starting in development mode with live reload..."
	docker-compose up

status:
	@docker-compose ps

shell:
	@echo "🐚 Opening shell in API container..."
	@docker-compose exec api bash
