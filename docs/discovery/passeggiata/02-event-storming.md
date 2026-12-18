# EventStorming: Passeggiata

_Ultimo aggiornamento: 2026-12-18 · Fonte: 01-domain-story.md · Stato: validato_

## Corsia
Una riga per passo, in ordine di tempo. Gli elementi assenti si indicano con `—`.

1. **Read Model**: calendario delle passeggiate prenotabili con i posti liberi → **Attore**: Ospite → **Comando**: Prenota passeggiata → **Sistema**: Prenotazioni → **Evento**: Prenotazione confermata → **Policy**: Quando la prenotazione è confermata, allora invia la conferma all'Ospite
2. **Read Model**: — → **Attore**: Policy della riga 1 → **Comando**: Invia conferma → **Sistema**: Prenotazioni → **Evento**: Conferma inviata → **Policy**: —
3. **Read Model**: prenotazione aperta dal link personale → **Attore**: Ospite → **Comando**: Rimuovi partecipante → **Sistema**: Prenotazioni → **Evento**: Partecipante rimosso → **Policy**: —
4. **Read Model**: prenotazione aperta dal link personale → **Attore**: Ospite → **Comando**: Disdici prenotazione → **Sistema**: Prenotazioni → **Evento**: Prenotazione disdetta → **Policy**: —
5. **Read Model**: calendario delle passeggiate → **Attore**: Gestore → **Comando**: Chiudi giornata → **Sistema**: Prenotazioni → **Evento**: Giornata chiusa → **Policy**: Quando una giornata con prenotazioni viene chiusa, allora annulla le sue passeggiate
6. **Read Model**: elenco delle prenotazioni → **Attore**: Gestore (o Policy della riga 5) → **Comando**: Annulla passeggiata → **Sistema**: Prenotazioni → **Evento**: Passeggiata annullata → **Policy**: Quando la passeggiata è annullata, allora avvisa chi ha prenotato
7. **Read Model**: — → **Attore**: Policy della riga 6 → **Comando**: Avvisa chi ha prenotato → **Sistema**: Prenotazioni → **Evento**: Avviso di annullamento inviato → **Policy**: —
8. **Read Model**: elenco dei partecipanti della passeggiata → **Attore**: Istruttore → **Comando**: — (consulta soltanto) → **Sistema**: — → **Evento**: — → **Policy**: —

## Regole emerse
- Le passeggiate esistono in automatico ogni sabato e domenica, in 2 turni (9:00–10:30 e 11:00–12:30), escluse le festività italiane e le giornate chiuse dal Gestore.
- Ogni passeggiata ha al massimo 8 partecipanti; chi prenota conta tra gli 8.
- Chi prenota deve avere almeno 16 anni.
- Si prenota fino alla mezzanotte del giorno prima e al massimo 8 settimane in anticipo.
- Partecipante rimosso, prenotazione disdetta o passeggiata annullata: i posti tornano liberi.
- Il pagamento resta fuori dalla piattaforma: si paga alla fine, come oggi.

## Eventi alternativi
- Prenotazione rifiutata: posti insufficienti per tutto il gruppo (da scenario: posti insufficienti nel turno scelto).
- Prenotazione rifiutata: chi prenota ha meno di 16 anni (da scenario: chi prenota ha meno di 16 anni).
- Prenotazione rifiutata: passeggiata non prenotabile, cioè oltre la mezzanotte del giorno prima, oltre 8 settimane, festività o giornata chiusa (da H3 e H4).
- Rimozione rifiutata: chi prenota non può rimuovere sé stesso (da H5).

## Hotspot
- **H1** (righe 3–4): Come disdice un Ospite senza account? → Risolto: con un link personale contenuto nella conferma.
- **H2** (riga 1): Posti insufficienti per tutto il gruppo? → Risolto: prenotazione rifiutata per intero, nessuna lista d'attesa. L'Ospite sceglie un altro turno o toglie i partecipanti in più.
- **H3** (riga 1): Fino a quando e con quanto anticipo si prenota? → Risolto: fino alla mezzanotte del giorno prima, al massimo 8 settimane in anticipo (limite provvisorio).
- **H4** (righe 1, 5): Chi crea le passeggiate? Si possono chiudere giornate? → Risolto: le passeggiate sono automatiche e il Gestore può chiudere giornate straordinarie.
- **H5** (righe 3–4): Si può togliere un singolo partecipante? → Risolto: sì, oppure si disdice tutta la prenotazione. Assunto e confermato: chi prenota non può togliere sé stesso, deve disdire tutto.
- **H6** (righe 1, 3, 4): Il Gestore va avvisato delle prenotazioni? → Risolto: no, consulta l'elenco quando vuole.
- **H7** (riga 8): L'elenco dei partecipanti sostituisce il calendario condiviso? → Risolto: sì, gli Istruttori lo consultano sulla piattaforma.
- **H8**: L'incasso va registrato sulla piattaforma? → Risolto: no, resta fuori per ora.
- **H9** (riga 5): Cosa succede se il Gestore chiude una giornata che ha già prenotazioni? → Assunto e confermato: le passeggiate di quella giornata vengono annullate e chi ha prenotato viene avvisato.
- **H10** (righe 3–4): Fino a quando l'Ospite può disdire o togliere partecipanti? → Assunto e confermato: fino all'inizio della passeggiata.

```mermaid
flowchart LR
    RM1[/"Read Model: calendario con posti liberi"/] --> A1(["Ospite"])
    A1 --> C1["Prenota passeggiata"]
    C1 --> S1{{"Prenotazioni"}}
    S1 --> E1>"Prenotazione confermata"]
    E1 --> P1["Policy: allora invia conferma"]
    P1 --> E2>"Conferma inviata"]
    A1 --> C3["Rimuovi partecipante / Disdici prenotazione"]
    C3 --> S1
    A2(["Gestore"]) --> C5["Chiudi giornata"]
    C5 --> S1
    S1 --> E5>"Giornata chiusa"]
    E5 --> P5["Policy: allora annulla passeggiate"]
    A2 --> C6["Annulla passeggiata"]
    P5 --> C6
    C6 --> S1
    S1 --> E6>"Passeggiata annullata"]
    E6 --> P6["Policy: allora avvisa chi ha prenotato"]
    RM8[/"Read Model: elenco partecipanti"/] --> A3(["Istruttore"])
```
