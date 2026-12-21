# demo-maneggio

Gestionale per un maneggio: cavalli, box, allievi, istruttori, lezioni e fide.
È il progetto pilota del metodo **AI-SDLC**: il codice è sviluppato con agenti (Claude Code, Gemini CLI)
seguendo le procedure del repo esterno `ai-sdlc-workflow`.

Stato attuale: **Slice 1 delle Passeggiate** (`docs/features/passeggiata-walking-skeleton/`). L'Ospite prenota
una Passeggiata del weekend, riceve la conferma con il link personale e può fare la Disdetta. Il Gestore annulla le
Passeggiate, e Gestore e Istruttori consultano l'elenco dei Partecipanti.

Gli account del personale si creano da terminale (la password viene chiesta due volte):

```bash
uv --directory backend run python -m maneggio.infrastructure.cli crea-account mario --ruolo gestore
```

In sviluppo le email all'Ospite non partono: compaiono nel log del backend (`INVIO_MESSAGGI=log`).

## Prerequisiti

- [uv](https://docs.astral.sh/uv/): gestisce Python 3.14+ e le dipendenze backend
- [bun](https://bun.sh/): package manager e runner per il frontend
- `make`: su macOS è incluso negli Xcode Command Line Tools; su Windows installa GNU make (`winget install GnuWin32.Make`, oppure `choco install make` / `scoop install make`)

## Setup

```bash
cp .env.example .env     # Windows (PowerShell): Copy-Item .env.example .env
make install             # uv sync + bun install
make migrate             # crea/aggiorna il DB SQLite (backend/maneggio.db)
```

## Sviluppo

In due terminali separati:

```bash
make dev-backend    # API su http://localhost:8000, OpenAPI su http://localhost:8000/docs
make dev-frontend   # UI su http://localhost:5173
```

Il frontend chiama `/api/*`; in sviluppo Vite lo inoltra al backend togliendo il prefisso
(`/api/health` → `http://localhost:8000/health`). Il target del proxy è `VITE_API_URL` in `.env`.

## Test e qualità

```bash
make test     # pytest e bun test
make format   # autoformat backend (ruff) e frontend (Biome)
make check    # lint, format-check, type-check (mypy, tsc) e test: obbligatorio prima di chiudere un task
```

I test usano SQLite in-memory: nessun file DB viene toccato.
`backend/tests/test_architecture.py` fallisce se un layer viola le regole di Clean Architecture (vedi `CLAUDE.md`).

## Database

`DATABASE_URL` (in `.env`) seleziona il database. Default: `sqlite:///./maneggio.db` (relativo a `backend/`).
Per passare a PostgreSQL (es. su Podman):

```bash
podman run -d --name maneggio-db -p 5432:5432 \
  -e POSTGRES_USER=maneggio -e POSTGRES_PASSWORD=maneggio -e POSTGRES_DB=maneggio postgres:17
uv --directory backend add "psycopg[binary]"
# in .env: DATABASE_URL=postgresql+psycopg://maneggio:maneggio@localhost:5432/maneggio
make migrate
```

Dominio e casi d'uso non cambiano: vedi [ADR 0001](docs/adr/0001-clean-architecture-e-sqlite.md).

## Collegare `ai-sdlc-workflow`

Le procedure (skill, comandi, agenti) vivono in un repo separato, clonato accanto a questo:

```bash
git clone <url-ai-sdlc-workflow> ../ai-sdlc-workflow
```

### Claude Code

Scegli una delle due modalità, in base a come è strutturato `ai-sdlc-workflow`.

- **Come plugin** (se il repo ha `.claude-plugin/plugin.json`).
  - Per una sessione: `claude --plugin-dir ../ai-sdlc-workflow`
  - In modo permanente, da un marketplace locale (se il repo ha `.claude-plugin/marketplace.json`), dentro Claude Code:
    ```
    /plugin marketplace add ../ai-sdlc-workflow
    /plugin install <nome-plugin>@<nome-marketplace>
    ```
- **Come skill sciolte**: crea un symlink di ogni skill in `~/.claude/skills/` (globale) o in `.claude/skills/` (solo questo progetto):
  ```bash
  ln -s "$(pwd)/../ai-sdlc-workflow/skills/<skill>" ~/.claude/skills/<skill>
  ```
  Su Windows: `New-Item -ItemType SymbolicLink -Path $HOME\.claude\skills\<skill> -Target <percorso>`.

Verifica con `/plugin` oppure `/skills` all'interno di Claude Code.

### Gemini CLI

Se il repo ha `gemini-extension.json`, collegalo come estensione locale (le modifiche al repo sono subito visibili):

```bash
gemini extensions link ../ai-sdlc-workflow
gemini extensions list
```

`GEMINI.md` (contesto di progetto) viene caricato automaticamente da Gemini CLI quando lavori in questa cartella.

## Struttura

Vedi l'indice in [`CLAUDE.md`](CLAUDE.md) e il glossario in [`docs/GLOSSARY.md`](docs/GLOSSARY.md).
