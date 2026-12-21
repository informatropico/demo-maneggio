# demo-maneggio: automazione locale (macOS, Linux, Windows con GNU make).
# Niente sintassi specifica della shell: solo `uv --directory` e `bun run --cwd`.

BACKEND  := backend
FRONTEND := frontend
UV       := uv --directory $(BACKEND)
BUN_RUN  := bun run --cwd $(FRONTEND)

.DEFAULT_GOAL := help
.PHONY: help install dev-backend dev-frontend migrate format test \
        check check-backend check-frontend

help: ## Mostra i comandi disponibili
	@echo "install        Installa dipendenze backend (uv) e frontend (bun)"
	@echo "dev-backend    Avvia FastAPI su http://localhost:8000 (reload)"
	@echo "dev-frontend   Avvia Vite su http://localhost:5173"
	@echo "migrate        Applica le migrazioni Alembic"
	@echo "format         Formatta backend (ruff) e frontend (biome)"
	@echo "test           Esegue i test pytest e bun test"
	@echo "check          Lint, format-check, type-check e test (obbligatorio)"

install:
	$(UV) sync
	bun install --cwd $(FRONTEND)

dev-backend:
	$(UV) run uvicorn maneggio.api.main:app --reload --port 8000

dev-frontend:
	$(BUN_RUN) dev

migrate:
	$(UV) run alembic upgrade head

format:
	$(UV) run ruff format .
	$(UV) run ruff check --fix .
	$(BUN_RUN) format

test:
	$(UV) run pytest
	$(BUN_RUN) test

check: check-backend check-frontend

check-backend:
	$(UV) run ruff check .
	$(UV) run ruff format --check .
	$(UV) run mypy
	$(UV) run pytest

check-frontend:
	$(BUN_RUN) lint
	$(BUN_RUN) typecheck
	$(BUN_RUN) test
