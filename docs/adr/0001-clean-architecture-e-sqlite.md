# 0001. Clean Architecture con SQLite portabile su PostgreSQL

- Stato: accettato
- Data: 2026-12-17

## Contesto

Il gestionale è il progetto pilota del metodo AI-SDLC. Serve un'infrastruttura leggera per partire subito,
ma il dominio deve restare stabile quando la persistenza passerà a PostgreSQL (su Podman).
Il codice è scritto in larga parte da agenti AI: le regole di dipendenza vanno fatte rispettare in automatico, non solo documentate.

## Decisione

- Backend organizzato in `domain/`, `application/`, `infrastructure/` e `api/` (Clean / Hexagonal Architecture).
- Il dominio definisce i port come `typing.Protocol`; l'infrastruttura li implementa; `api/dependencies.py` è la composition root.
- Persistenza con SQLAlchemy 2 e Alembic; URL da `DATABASE_URL`. SQLite in locale, SQLite in-memory nei test.
- Migrazioni Alembic con `render_as_batch=True` per la compatibilità ALTER su SQLite.
- `tests/test_architecture.py` analizza gli import (AST) e fallisce se un layer viola le regole.

## Conseguenze

- Il passaggio a PostgreSQL richiede solo un driver (es. `psycopg`) e un nuovo `DATABASE_URL`.
- SQLite non applica alcuni vincoli come PostgreSQL (tipi, concorrenza): prima della migrazione va prevista una suite di test anche contro PostgreSQL.
- Più file e indirezione rispetto a un CRUD diretto: è il prezzo accettato per l'isolamento del dominio.
