# 0002. Passeggiata: capienza atomica, accesso del personale e invio messaggi

- Stato: accettato
- Data: 2026-12-21

## Contesto

La Slice 1 del contesto Passeggiata (`docs/features/passeggiata-walking-skeleton/`) introduce le prime regole di business con stato condiviso:
- una Passeggiata non supera mai 8 Partecipanti, nemmeno con Prenotazioni contemporanee;
- l'Ospite non ha account, Gestore e Istruttori sì;
- l'Ospite riceve email di conferma e di Annullamento;
- tutte le date sono nell'ora italiana.
Il progetto deve restare portabile su PostgreSQL (ADR 0001) e senza dipendenze superflue.

## Decisione

- **Passeggiate calcolate**: le Passeggiate si ricavano dal calendario (sabati e domeniche, 2 Turni, 56 giorni). In DB esiste una riga solo dopo la prima Prenotazione o il primo Annullamento, con stato e contatore `posti_occupati`.
- **Capienza atomica**: i posti si occupano con un solo `UPDATE … WHERE posti_occupati + n <= 8 AND NOT annullata`, nella stessa transazione che salva la Prenotazione. La riga si crea con `INSERT … ON CONFLICT DO NOTHING` (dialetto SQLite o PostgreSQL). Nessun lock applicativo.
- **Ora**: port `Orologio` nel dominio, fuso `Europe/Rome` con `zoneinfo`. Nei test l'orologio è fisso.
- **Link personale**: token casuale di 32 byte (`secrets`). In DB si salva solo lo SHA-256.
- **Accesso del personale**: account creati da terminale (`python -m maneggio.infrastructure.cli crea-account`). Password con `hashlib.scrypt`. Sessione di 12 ore in un cookie HttpOnly e SameSite=Lax, con il token salvato come impronta. `COOKIE_SICURO=true` in HTTPS.
- **Invio messaggi**: port `InvioMessaggi` con due adapter, log (sviluppo) e SMTP con `smtplib` (uso reale), scelti con `INVIO_MESSAGGI`. Un invio fallito si registra nel log e non annulla la Prenotazione.
- **Frontend**: navigazione con hash, nessuna libreria nuova. La logica pura si testa con `bun test`, inserito in `make check`.

## Conseguenze

- La regola degli 8 Partecipanti è garantita dal database: il test concorrente su SQLite file la verifica, ma va ripetuto su PostgreSQL prima della migrazione.
- Turni e finestra sono costanti nel dominio: renderli configurabili (PASS-S3.1) richiederà di salvare le Passeggiate o una loro configurazione.
- L'invio delle email è sincrono: con molti Ospiti da avvisare l'Annullamento rallenta. Se servirà, si passerà a una coda.
- Nessuna dipendenza nuova, né Python né JavaScript.
