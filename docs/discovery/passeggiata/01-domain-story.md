# Domain Story: Passeggiata

_Ultimo aggiornamento: 2026-12-18 · Stato: validato_

## Caso raccontato
Una persona, anche senza essere registrata, vuole fare una passeggiata a cavallo con alcuni amici o familiari un sabato o una domenica mattina. Oggi scrive su WhatsApp o telefona al Gestore. Con la piattaforma prenota da sola e riceve la conferma automatica. Il giorno della passeggiata gli Istruttori accolgono il gruppo e il Gestore incassa alla fine.

> Termini provvisori, da fissare al passo 3: **Ospite** (chi prenota senza essere registrato, al posto di "utente guest") e **Gestore** (il titolare del maneggio, da non confondere con il Proprietario di un cavallo).

## Happy path
1. Ospite -> sceglie -> turno di una passeggiata
2. Ospite -> inserisce -> i propri dati
3. Ospite -> aggiunge -> altri partecipanti
4. Ospite -> invia -> prenotazione
5. Sistema -> conferma -> prenotazione
6. Sistema -> invia -> conferma scritta -> Ospite
7. Istruttore -> consulta -> elenco dei partecipanti della passeggiata
8. Istruttore -> accoglie -> partecipanti
9. Istruttore -> guida -> passeggiata
10. Gestore -> incassa -> pagamento -> Ospite

## Annotazioni
- [n. 1] Le passeggiate si svolgono ogni sabato e domenica in 2 turni fissi: 9:00–10:30 e 11:00–12:30. Sono escluse le festività italiane.
- [n. 1] La passeggiata è aperta a tutti, di qualsiasi livello di esperienza.
- [n. 1] Ogni passeggiata ha al massimo 8 partecipanti.
- [n. 2] Dati di chi prenota: nome, cognome, data di nascita, telefono, email.
- [n. 2] Chi prenota deve avere almeno 16 anni, partecipa sempre e conta tra gli 8 partecipanti.
- [n. 3] Dati di ogni altro partecipante: nome, cognome, data di nascita.
- [n. 3] Se ci sono bambini sotto i 10 anni, il Gestore valuta un accompagnatore, nel caso servano i pony. La decisione si prende il giorno della passeggiata.
- [n. 5] Se nel turno ci sono abbastanza posti, la prenotazione è confermata subito, senza intervento del Gestore.
- [n. 6] Oggi la conferma la scrive il Gestore via messaggio o email. In futuro la invierà il Sistema.
- [n. 7] Oggi il Gestore scrive i nomi dei partecipanti dentro l'evento di un calendario condiviso con gli Istruttori.
- [n. 8–9] Gli Istruttori si occupano di tutto durante la passeggiata, inclusa l'assegnazione dei cavalli.
- [n. 10] Si paga tutto alla fine, a passeggiata conclusa.

## Scenari alternativi
- Nel turno scelto non ci sono abbastanza posti per tutti i partecipanti.
- Chi prenota ha meno di 16 anni.
- Tra i partecipanti ci sono bambini sotto i 10 anni: il giorno della passeggiata serve un accompagnatore o un pony.
- L'Ospite disdice la prenotazione, anche il giorno stesso della passeggiata.
- Il Gestore annulla la passeggiata e lo comunica a chi ha prenotato. Solo il Gestore può annullare una passeggiata.
- Un partecipante non si presenta: oggi non ha conseguenze.
- (Futuro) L'Ospite versa una caparra al momento della prenotazione. Con le caparre arriveranno regole per disdette e mancate presentazioni.
- (Futuro) Chi prenota è un accompagnatore che resta a terra e non conta tra i partecipanti.

```mermaid
sequenceDiagram
    actor O as Ospite
    participant S as Sistema
    actor I as Istruttore
    actor G as Gestore
    O->>O: 1. sceglie turno
    O->>O: 2–3. inserisce dati e partecipanti
    O->>S: 4. invia prenotazione
    S->>S: 5. conferma prenotazione
    S->>O: 6. invia conferma scritta
    I->>I: 7. consulta elenco partecipanti
    I->>O: 8–9. accoglie e guida la passeggiata
    G->>O: 10. incassa pagamento
```
