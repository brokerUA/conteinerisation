.PHONY: up down test logs build clean

up: ## Start all services (build if needed)
	docker compose up -d --build

down: ## Stop all services
	docker compose down

test: ## Test both API endpoints
	@echo "--- GET / ---"
	@curl -sf http://localhost:8000/ | python3 -m json.tool
	@echo "--- GET /health ---"
	@curl -sf http://localhost:8000/health | python3 -m json.tool

logs: ## Tail logs for all services
	docker compose logs -f

build: ## Build the app image only (no compose)
	docker build -t demo-app .

clean: ## Stop services and remove volumes (destructive)
	docker compose down -v
