.PHONY: help install dev backend frontend lint format typecheck test build clean

VENV := .venv
PY := $(VENV)/bin/python
PIP := $(VENV)/bin/pip

help: ## Show this help
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  \033[36m%-12s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

$(VENV):
	python3 -m venv $(VENV)
	$(PIP) install --upgrade pip

install: $(VENV) ## Install backend + frontend dev deps
	$(PIP) install -r backend/requirements-dev.txt
	cd frontend && npm install

dev: ## Start both servers (Ctrl-C stops both)
	@echo "Starting backend on :8000 and frontend on :5173..."
	@trap 'kill 0' INT EXIT; \
		(cd backend && ../$(VENV)/bin/uvicorn main:app --reload --port 8000) & \
		(cd frontend && npm run dev) & \
		wait

backend: ## Backend only
	cd backend && ../$(VENV)/bin/uvicorn main:app --reload --port 8000

frontend: ## Frontend only
	cd frontend && npm run dev

lint: ## ruff + eslint
	$(VENV)/bin/ruff check backend
	$(VENV)/bin/ruff format --check backend
	cd frontend && npm run lint

format: ## ruff format + prettier
	$(VENV)/bin/ruff format backend
	$(VENV)/bin/ruff check --fix backend
	cd frontend && npm run format

typecheck: ## mypy + tsc
	$(VENV)/bin/mypy backend
	cd frontend && npm run typecheck

test: ## pytest
	cd backend && ../$(VENV)/bin/pytest

build: ## Production frontend build
	cd frontend && npm run build

clean: ## Remove venv, node_modules, build artifacts
	rm -rf $(VENV) frontend/node_modules frontend/dist
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
	find . -name '.pytest_cache' -type d -prune -exec rm -rf {} +
	find . -name '.ruff_cache' -type d -prune -exec rm -rf {} +
	find . -name '.mypy_cache' -type d -prune -exec rm -rf {} +
