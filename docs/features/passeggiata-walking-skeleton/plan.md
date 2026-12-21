# Plan: Passeggiata, Walking Skeleton

_Ultimo aggiornamento: 2026-12-21 · Fonti: docs/features/passeggiata-walking-skeleton/intent.md, spec.md · Stato: approvato, implementato_

## Obiettivo
Rendere usabile la Slice 1 di Passeggiata dall'inizio alla fine. L'Ospite vede il calendario delle Passeggiate con i posti liberi, fa una Prenotazione, riceve la conferma con il link personale e può fare la Disdetta. Il Gestore annulla una Passeggiata e gli Ospiti vengono avvisati. Gestore e Istruttori consultano l'elenco dei Partecipanti con il proprio account. Il piano copre R1–R30 e N1–N6 della spec e rispetta i layer `domain/`, `application/`, `infrastructure/` e `api/` (ADR 0001).

## Decisioni tecniche
Vanno registrate nell'ADR 0002 (task 14).
- **Passeggiate calcolate**: le Passeggiate si ricavano dal calendario (sabati, domeniche, 2 Turni). Una riga in DB si crea solo alla prima Prenotazione o al primo Annullamento, con stato e contatore dei posti occupati.
- **Capienza (R16)**: un solo UPDATE condizionale (`posti_occupati + n <= 8` e Passeggiata non annullata). È atomico su SQLite e su PostgreSQL, senza lock applicativi.
- **Ora**: port `Orologio` nel dominio, con data e ora nell'ora italiana (`zoneinfo`, `Europe/Rome`). Nei test si usa un orologio fisso, lunedì 21/12/2026.
- **Link personale (N1)**: token casuale generato con `secrets`. In DB se ne salva solo l'hash.
- **Invio messaggi**: port nel dominio. Gli adapter sono tre: finto nei test, log in sviluppo, SMTP con `smtplib` nell'uso reale. Un invio fallito si registra nel log e non annulla la Prenotazione (R19).
- **Accesso del personale**: gli account si creano con un comando da terminale, quindi nella piattaforma non c'è gestione account. Password con `hashlib.scrypt`. Sessione con un cookie HttpOnly e un token salvato in DB. Nessuna nuova dipendenza.
- **Frontend**: navigazione con hash (`#/`, `#/prenotazione/<token>`, `#/personale`), senza librerie nuove. La logica pura si testa con `bun test`, che viene aggiunto a `make check`.

## File da creare/modificare
| File | Azione | Motivo |
|---|---|---|
| `backend/src/maneggio/domain/passeggiata/` (`turno.py`, `calendario.py`, `prenotazione.py`, `ports.py`) | nuovo | Turni, calendario, regole della Prenotazione, port Orologio, Repository, InvioMessaggi, Accesso del personale (R1–R13, N3, N4) |
| `backend/src/maneggio/application/passeggiata/` (un modulo per caso d'uso) | nuovo | Consulta calendario, Prenota passeggiata, Consulta prenotazione, Disdici prenotazione, Annulla passeggiata, Elenco partecipanti, Accedi (R2–R30) |
| `backend/src/maneggio/infrastructure/db/models.py` | nuovo | Modelli ORM: Passeggiata, Prenotazione, Partecipante, Account, Sessione |
| `backend/src/maneggio/infrastructure/db/passeggiata_repository.py` | nuovo | Repository con l'UPDATE condizionale dei posti (R14–R16) |
| `backend/src/maneggio/infrastructure/orologio.py` | nuovo | Orologio di sistema nell'ora italiana (N3, N4) |
| `backend/src/maneggio/infrastructure/messaggi/` (`log.py`, `smtp.py`) | nuovo | Adapter di Invio messaggi (R18, R19, R26) |
| `backend/src/maneggio/infrastructure/accesso/` (`password.py`, `sessioni.py`) | nuovo | Hash delle password e sessioni del personale (R27, R29, R30) |
| `backend/src/maneggio/infrastructure/cli.py` | nuovo | Comando per creare gli account di Gestore e Istruttori |
| `backend/src/maneggio/infrastructure/config.py` | modifica | Impostazioni SMTP, scelta dell'adapter di invio, durata della sessione |
| `backend/migrations/versions/0001_passeggiata.py` | nuovo | Prima migrazione delle tabelle di Passeggiata |
| `backend/src/maneggio/api/routes/passeggiate.py` | nuovo | Calendario e Prenotazione (R2–R15, R17) |
| `backend/src/maneggio/api/routes/prenotazioni.py` | nuovo | Link personale e Disdetta (R20–R24) |
| `backend/src/maneggio/api/routes/personale.py` | nuovo | Login e logout, Annullamento, elenco dei Partecipanti (R25–R30) |
| `backend/src/maneggio/api/dependencies.py` | modifica | Cablaggio di casi d'uso e adapter |
| `backend/src/maneggio/api/main.py` | modifica | Registrazione dei nuovi router |
| `backend/tests/conftest.py` | modifica | Fixture: tabelle in memoria, Orologio fisso, Invio messaggi finto, account di prova |
| `backend/tests/domain/`, `tests/application/`, `tests/infrastructure/`, `tests/api/` | nuovo | Test elencati in "Proof" |
| `.env.example` | modifica | Variabili SMTP e adapter di invio |
| `frontend/src/api/passeggiate.ts`, `frontend/src/api/personale.ts` | nuovo | Client HTTP |
| `frontend/src/pages/` (`Calendario.tsx`, `Prenota.tsx`, `LinkPersonale.tsx`, `Personale.tsx`) | nuovo | Pagine dell'Ospite e del personale |
| `frontend/src/logic/` e `*.test.ts` | nuovo | Logica pura (posti, validazione del modulo, navigazione) testata con `bun test` |
| `frontend/src/App.tsx`, `frontend/src/index.css` | modifica | Navigazione con hash, stile adatto allo smartphone (N6) |
| `frontend/package.json`, `Makefile` | modifica | Script `test` (`bun test`) e suo inserimento in `check-frontend` |
| `docs/adr/0002-passeggiata-capienza-accesso-messaggi.md`, `docs/adr/README.md` | nuovo / modifica | Registrazione delle decisioni tecniche |

## Ordine dei task
Ordinati per esecuzione, dal più rischioso. Ogni task parte da un test che fallisce.

### 1. Calendario nel dominio
- **Requisiti**: R1, R2, R13, N3, N4
- **Dipende da**: nessuno
- **File**: `domain/passeggiata/turno.py`, `calendario.py`, `ports.py` (Orologio)
- **Cosa**: Turni 9:00–10:30 e 11:00–12:30. Passeggiate dei sabati e delle domeniche tra oggi e oggi + 56 giorni. "Già iniziata" calcolato nell'ora italiana.
- **Verifica**: `tests/domain/test_calendario.py`. Con oggi 21/12/2026 l'ultimo giorno è domenica 14/02/2027 (A3); il 26/12 è presente (A4); il cambio di ora legale del 28/03/2027 è gestito. Comando: `uv --directory backend run pytest tests/domain`.

### 2. Regole della Prenotazione nel dominio
- **Requisiti**: R5–R12
- **Dipende da**: 1
- **File**: `domain/passeggiata/prenotazione.py`
- **Cosa**: dati obbligatori, Ospite tra i Partecipanti, da 1 a 8 Partecipanti, informativa accettata, data di nascita non futura, Passeggiata annullata o già iniziata. Ogni rifiuto ha un motivo esplicito.
- **Verifica**: `tests/domain/test_prenotazione.py`, con gli esempi B1, B2, B3, C1–C5.

### 3. Persistenza e capienza concorrente
- **Requisiti**: R14, R15, R16
- **Dipende da**: 2
- **File**: `infrastructure/db/models.py`, `passeggiata_repository.py`, `migrations/versions/0001_passeggiata.py`
- **Cosa**: tabelle, migrazione, occupazione dei posti con l'UPDATE condizionale, hash del link personale.
- **Verifica**: `tests/infrastructure/test_capienza_concorrente.py`. Con 2 posti liberi, due Prenotazioni in parallelo (da 2 e da 1) su SQLite file: una confermata, una rifiutata, mai 9 Partecipanti (D3). Più `uv --directory backend run alembic upgrade head` su un DB vuoto.

### 4. Caso d'uso Prenota passeggiata
- **Requisiti**: R14, R15, R17, R18, R19, N5
- **Dipende da**: 3
- **File**: `application/passeggiata/prenota_passeggiata.py`
- **Cosa**: validazione, occupazione dei posti, link personale, invio della conferma. Un invio fallito non annulla la Prenotazione.
- **Verifica**: `tests/application/test_prenota_passeggiata.py` con Orologio fisso e Invio messaggi finto. Esempi D1, D2, D4, E1, E2, E3.

### 5. API: calendario e Prenotazione
- **Requisiti**: R2, R3, R4, R5–R15, R17
- **Dipende da**: 4
- **File**: `api/routes/passeggiate.py`, `api/dependencies.py`, `api/main.py`, `tests/conftest.py`
- **Cosa**: endpoint del calendario con i posti liberi e lo stato "annullata"; endpoint della Prenotazione con i motivi di rifiuto.
- **Verifica**: `tests/api/test_calendario.py` (A1, A2, A5) e `tests/api/test_prenotazione.py` (B4, C4, D2).

### 6. Link personale e Disdetta
- **Requisiti**: R20–R24, N1, N2
- **Dipende da**: 5
- **File**: `application/passeggiata/consulta_prenotazione.py`, `disdici_prenotazione.py`, `api/routes/prenotazioni.py`
- **Cosa**: consultazione della propria Prenotazione e Disdetta fino all'inizio della Passeggiata.
- **Verifica**: `tests/api/test_link_personale.py`, con gli esempi F1–F5. Due link diversi non hanno parti in comune e un link non rivela dati di altre Prenotazioni.

### 7. Accesso del personale
- **Requisiti**: R27, R29, R30
- **Dipende da**: 3
- **File**: `infrastructure/accesso/`, `infrastructure/cli.py`, `application/passeggiata/accedi.py`, `api/routes/personale.py` (login e logout)
- **Cosa**: account con ruolo Gestore o Istruttore, comando di creazione, login con cookie di sessione, logout.
- **Verifica**: `tests/api/test_accesso_personale.py`. Password sbagliata rifiutata, cookie HttpOnly, logout che invalida la sessione. Più `tests/infrastructure/test_cli.py`.

### 8. Annullamento
- **Requisiti**: R25–R28
- **Dipende da**: 6, 7
- **File**: `application/passeggiata/annulla_passeggiata.py`, `api/routes/personale.py`
- **Cosa**: solo il Gestore, solo prima dell'inizio, in modo definitivo; avviso alle sole Prenotazioni confermate.
- **Verifica**: `tests/api/test_annullamento.py`, con gli esempi G1–G6.

### 9. Elenco dei Partecipanti
- **Requisiti**: R29, R30
- **Dipende da**: 7
- **File**: `application/passeggiata/elenco_partecipanti.py`, `api/routes/personale.py`
- **Cosa**: Partecipanti delle Prenotazioni confermate, raggruppati per Prenotazione, con telefono ed email dell'Ospite.
- **Verifica**: `tests/api/test_elenco_partecipanti.py`, con gli esempi H1, H2, H3.

### 10. Adapter di Invio messaggi
- **Requisiti**: R18, R19, R26
- **Dipende da**: 4
- **File**: `infrastructure/messaggi/log.py`, `smtp.py`, `infrastructure/config.py`, `.env.example`
- **Cosa**: testo della conferma e dell'avviso di Annullamento; scelta dell'adapter da configurazione.
- **Verifica**: `tests/infrastructure/test_invio_messaggi.py`, con un server SMTP finto locale (stdlib) e un server non raggiungibile che deve dare un errore registrato, senza eccezioni.

### 11. Frontend: calendario e Prenotazione
- **Requisiti**: R2–R5, R6, R17, N6
- **Dipende da**: 5
- **File**: `src/api/passeggiate.ts`, `src/pages/Calendario.tsx`, `Prenota.tsx`, `src/logic/`, `App.tsx`, `index.css`, `package.json`, `Makefile`
- **Cosa**: calendario per weekend, modulo con Ospite e Partecipanti, informativa provvisoria, pagina di conferma con il link personale.
- **Verifica**: `bun run --cwd frontend test` sulla validazione del modulo e sulla navigazione; `make check` verde.

### 12. Frontend: link personale
- **Requisiti**: R20–R24
- **Dipende da**: 6, 11
- **File**: `src/pages/LinkPersonale.tsx`
- **Cosa**: dettaglio della Prenotazione con stato e pulsante di Disdetta.
- **Verifica**: `bun test` sulla logica di stato (Disdetta possibile o no); `make check` verde.

### 13. Frontend: area del personale
- **Requisiti**: R25, R27, R29, R30
- **Dipende da**: 8, 9, 11
- **File**: `src/api/personale.ts`, `src/pages/Personale.tsx`
- **Cosa**: login, elenco dei Partecipanti per Passeggiata, pulsante di Annullamento visibile solo al Gestore.
- **Verifica**: `bun test` sulla logica dei permessi visibili; `make check` verde.

### 14. ADR e documentazione
- **Requisiti**: nessuno (tracciabilità)
- **Dipende da**: 1–13
- **File**: `docs/adr/0002-passeggiata-capienza-accesso-messaggi.md`, `docs/adr/README.md`
- **Cosa**: le decisioni tecniche di questo piano.
- **Verifica**: revisione dell'utente.

## Variazioni durante l'implementazione
Piccole variazioni rispetto al piano approvato, segnalate durante il lavoro. Nessuna cambia requisiti, decisioni tecniche o ordine dei task.
- **Task 5**: l'adapter di Invio messaggi nel log (`infrastructure/messaggi/log.py`) è stato creato nel task 5 invece che nel 10, perché serviva per cablare le API. Il task 10 ha aggiunto SMTP, testi delle email e scelta da configurazione.
- **Task 3**: `migrations/env.py` non importava i modelli ORM, quindi `alembic --autogenerate` vedeva un metadata vuoto. Ora li importa, e `tests/infrastructure/test_migrazioni.py` (nuovo) verifica che migrazione e modelli coincidano.
- **Task 7**: oltre a `password.py` e `sessioni.py`, l'accesso del personale ha `infrastructure/accesso/account.py` (nuovo) per il repository degli account. `Ruolo` e `Account` stanno in `domain/passeggiata/personale.py` (nuovo).
- **Task 10**: i testi delle email stanno in `infrastructure/messaggi/testi.py` (nuovo), condivisi dagli adapter log e SMTP.
- **Task 11–13**: `bun test` gira senza nuove dipendenze, ma `tsc` non conosce i tipi di `bun:test`. Per non aggiungere `@types/bun`, i file `*.test.ts` sono esclusi da `tsconfig.app.json`: li eseguono `bun test` e li controlla Biome. I task 11 e 12 sono in un solo commit perché condividono `App.tsx`.
- **Verifica nel browser**: le email del log non comparivano con uvicorn, che configura solo i propri logger. Ora `api/main.py` configura il logger `maneggio`, e `migrations/env.py` usa `disable_existing_loggers=False` (prima spegneva i logger dell'app). Test: `tests/test_log_messaggi.py` (nuovo).
- **Dopo la review (2026-12-21)**: correzioni concordate con l'utente; la spec registra R31–R33 e gli esempi C7, D5, G7.
  - `AnnullaPasseggiata` restituisce un `EsitoAnnullamento`: l'API dà `ospiti_avvisati` (solo i recapitati) e `avvisi_non_recapitati` con telefono ed email; l'area del personale li mostra (R33).
  - La risposta della Prenotazione ha `conferma_inviata`; la conferma a schermo dice se l'email non è partita (R19, E3).
  - `Prenota.tsx` mostra perché una Passeggiata annullata, completa, iniziata o fuori calendario non si prenota, invece del modulo (`motivoNonPrenotabile` in `logic/calendario.ts`).
  - Turno nelle email con il trattino lungo, "9:00–10:30" (E1); `backend/pyproject.toml` lo ammette in ruff (`allowed-confusables`). Chiavi React per posizione negli elenchi dei Partecipanti.
  - Glossario: Personale, Informativa, Link personale, Posti liberi.
- **Proof**: in più rispetto alla tabella, `tests/infrastructure/test_repository_prenotazioni.py`, `tests/test_dipendenze.py` e i test `bun test` in `frontend/src/logic/*.test.ts`.

## Rischi e assunzioni tecniche
- **Rischio**: la concorrenza su SQLite non riflette quella di PostgreSQL → il test del task 3 copre l'UPDATE atomico; va ripetuto su PostgreSQL prima della migrazione (già previsto dall'ADR 0001).
- **Rischio**: il fuso `Europe/Rome` dipende dai dati tz del sistema → se mancano in qualche ambiente, si aggiunge `tzdata` con `uv add`.
- **Rischio**: testo dell'informativa non ancora disponibile → testo provvisorio, da sostituire con quello del Gestore prima dell'uso reale.
- **Rischio**: il frontend non ha test dei componenti → la logica pura passa a `bun test`, i flussi visivi e N6 si verificano a mano.
- **Assunzione**: `bun test` è disponibile senza nuove dipendenze, verificato da `bun --version` durante il task 11.
- **Assunzione**: l'invio delle email è sincrono e avviene dopo il salvataggio della Prenotazione; per i volumi di un maneggio basta.

## Proof: test automatici di verifica
| Requisito | Test | Comando |
|---|---|---|
| R1, R2, R13, N3, N4 | `tests/domain/test_calendario.py` | `uv --directory backend run pytest tests/domain` |
| R3, R4 | `tests/api/test_calendario.py` | `uv --directory backend run pytest tests/api` |
| R5–R12 | `tests/domain/test_prenotazione.py`, `tests/api/test_prenotazione.py` | `uv --directory backend run pytest -k prenotazione` |
| R14, R15, R16 | `tests/infrastructure/test_capienza_concorrente.py`, `tests/application/test_prenota_passeggiata.py` | `uv --directory backend run pytest -k "capienza or prenota"` |
| R17, R18, R19, N5 | `tests/application/test_prenota_passeggiata.py`, `tests/infrastructure/test_invio_messaggi.py` | `uv --directory backend run pytest -k "prenota or messaggi"` |
| R20–R24, N1, N2 | `tests/api/test_link_personale.py` | `uv --directory backend run pytest -k link_personale` |
| R25–R28, R33 | `tests/api/test_annullamento.py` | `uv --directory backend run pytest -k annullamento` |
| R29, R30 | `tests/api/test_elenco_partecipanti.py`, `tests/api/test_accesso_personale.py` | `uv --directory backend run pytest -k "elenco or accesso"` |
| R31, R32 | `frontend/src/logic/modulo.test.ts` (`riepilogoPosti`, `sottoI10Anni`) | `bun run --cwd frontend test` |
| N6 | controllo manuale | `make dev-backend` e `make dev-frontend` |

**End-to-end**: `tests/api/test_slice1_end_to_end.py` percorre tutti i criteri di successo dell'intento. Calendario, Prenotazione da 3, conferma registrata dall'invio finto, Disdetta, nuova Prenotazione, Annullamento del Gestore con avviso, elenco visto dall'Istruttore. Alla fine `make check` deve essere verde.

**Controllo manuale (N6)**: flusso completo da un browser con viewport di uno smartphone (360 px). Un test automatico dell'aspetto richiederebbe un browser headless, che il progetto non ha.
