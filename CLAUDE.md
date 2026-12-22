# demo-maneggio

Gestionale per un maneggio. Progetto pilota del metodo AI-SDLC.
Le procedure di lavoro (spec, plan, review, ecc.) vivono nel repo esterno `ai-sdlc-workflow`: qui solo il contesto del progetto.

## Regola obbligatoria

**Esegui `make check` prima di dichiarare chiuso qualsiasi task.** Deve essere verde.
Esegue: ruff (lint e format), mypy strict, pytest (backend); Biome e `tsc` (frontend).

## Stack

- Backend: Python 3.14+, FastAPI, SQLAlchemy 2, Alembic, pydantic-settings. Dipendenze **solo con `uv`**.
- DB: SQLite locale (`DATABASE_URL` in `.env`), portabile su PostgreSQL. Test: SQLite in-memory.
- Frontend: React, TypeScript e Vite. **Solo `bun`** (mai npm, yarn o pnpm). Lint e format con **Biome**.
- Automazione: `Makefile` (`make help`).

## Struttura

```
backend/
  src/maneggio/
    domain/          entità, value object, port (Protocol). Python puro.
    application/     casi d'uso: comandi e query. Dipende solo da domain/.
    infrastructure/  DB (SQLAlchemy), repository, config. Implementa i port.
    api/             FastAPI: route, schemi HTTP, composition root (dependencies.py).
  migrations/        Alembic
  tests/             pytest (test_architecture.py fa rispettare i layer)
frontend/src/        React; client HTTP in src/api/
docs/GLOSSARY.md     Ubiquitous Language
docs/adr/            Architecture Decision Records
```

## Regole di Clean Architecture

- `domain/` **non importa mai** `application`, `infrastructure`, `api`, FastAPI, SQLAlchemy, Pydantic.
- `application/` importa solo `domain/`. Accede all'esterno solo tramite port definiti nel dominio.
- `infrastructure/` implementa i port. Non importa `api/` né FastAPI.
- `api/` è l'unico punto in cui si cablano casi d'uso e adapter (`api/dependencies.py`).
- I modelli ORM restano in `infrastructure/`: mai esporli al dominio né all'API.
- Le violazioni rompono `tests/test_architecture.py`: non aggirarlo, correggi la dipendenza.

## Linguaggio del dominio

- Prima di avviare una nuova discovery, un `intent.md` o una `spec.md`, leggi per prima [`docs/discovery/00-context-map.md`](docs/discovery/00-context-map.md) (contesti, classificazione e relazioni già note), poi `docs/GLOSSARY.md` e tutti i `docs/discovery/*/03-context-canvas.md` esistenti per verificare eventuali conflitti su termini, risorse condivise o assunzioni.
- Usa i termini di [`docs/GLOSSARY.md`](docs/GLOSSARY.md) nel codice, nei test e nelle conversazioni.
- Termine nuovo o ambiguo? Aggiorna prima il glossario.
- Decisioni architetturali rilevanti: nuovo ADR in `docs/adr/` (vedi `docs/adr/README.md`).

## Comandi rapidi

```
make install       # uv sync + bun install
make dev-backend   # http://localhost:8000 (docs: /docs)
make dev-frontend  # http://localhost:5173
make migrate       # alembic upgrade head
make format        # autoformat
make check         # obbligatorio prima di chiudere
```

Comandi singoli: `uv --directory backend run pytest -k nome`, `bun run --cwd frontend lint`.
