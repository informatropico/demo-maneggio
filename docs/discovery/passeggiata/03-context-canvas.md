# Bounded Context Canvas: Passeggiata

_Ultimo aggiornamento: 2026-12-18 · Fonti: 01-domain-story.md, 02-event-storming.md · Stato: validato_

## Scopo
Permettere a chiunque, anche senza account, di prenotare da solo una Passeggiata del weekend, togliendo al Gestore la gestione manuale via WhatsApp e telefono.

## Confini

### Principale
- **Prenotazione passeggiate**: calendario delle Passeggiate, Prenotazioni, Disdette, Rimozioni di partecipanti, Giornate chiuse e Annullamenti, con le relative regole.

### Separati sfiorati
- **Lezioni e Allievi**: nessuno scambio per ora. La Passeggiata non è una Lezione e l'Ospite non è un Allievo. In comune hanno solo gli Istruttori.
- **Pagamenti**: per ora nessuno scambio, perché si paga alla fine fuori dalla piattaforma. In futuro entrerà la caparra versata, con le regole su Disdette e mancate presentazioni.

### Supporto
- **Invio messaggi**: recapita all'Ospite la conferma (con il link personale) e l'avviso di Annullamento.
- **Calendario delle festività italiane**: dice quali sabati e domeniche sono festivi.
- **Accesso del personale**: riconosce il Gestore e gli Istruttori, che a differenza dell'Ospite hanno un account.

## Responsabilità del contesto principale
- Generare in automatico le Passeggiate: ogni sabato e domenica, 2 Turni (9:00–10:30 e 11:00–12:30), escluse festività e Giornate chiuse.
- Rendere prenotabili solo le Passeggiate tra la mezzanotte del giorno prima e 8 settimane in avanti.
- Non superare mai 8 Partecipanti per Passeggiata. Se i posti non bastano, rifiutare la Prenotazione per intero.
- Richiedere che l'Ospite abbia almeno 16 anni e che sia tra i Partecipanti.
- Confermare subito la Prenotazione se le regole sono rispettate e inviare la conferma con il link personale.
- Permettere all'Ospite, tramite il link personale e fino all'inizio della Passeggiata, la Disdetta o la Rimozione di un partecipante diverso da sé.
- Liberare i posti dopo Disdetta, Rimozione di un partecipante e Annullamento.
- Annullare le Passeggiate di una Giornata chiusa che ha già Prenotazioni e avvisare gli Ospiti.
- Mostrare l'elenco dei Partecipanti di ogni Passeggiata a Gestore e Istruttori, indicando i bambini sotto i 10 anni.

## Ingressi e uscite
- **Ingressi**: Prenota passeggiata, Rimuovi partecipante, Disdici prenotazione (dall'Ospite); Chiudi giornata, Annulla passeggiata (dal Gestore); elenco delle festività (dal Calendario delle festività).
- **Uscite**: Prenotazione confermata e Passeggiata annullata, verso Invio messaggi per la conferma e l'avviso all'Ospite; elenco dei Partecipanti, consultato da Gestore e Istruttori.

## Fuori dai confini
- Pagamento e caparra.
- Assegnazione dei cavalli e dei pony, e decisione sull'accompagnatore per i bambini sotto i 10 anni: la prendono gli Istruttori il giorno stesso.
- Registrazione delle presenze e conseguenze delle mancate presentazioni.
- Avvisi al Gestore su nuove Prenotazioni o Disdette.
- Account e registrazione dell'Ospite.
- Accompagnatore che resta a terra e non conta tra i Partecipanti (futuro).

## Assunzioni
- Chi fa la Prenotazione non può rimuovere sé stesso: se non viene più, fa la Disdetta di tutta la Prenotazione (H5, confermata).
- Una Giornata chiusa con Prenotazioni già presenti comporta l'Annullamento delle sue Passeggiate e l'avviso agli Ospiti (H9, confermata).
- Disdetta e Rimozione di un partecipante sono possibili fino all'inizio della Passeggiata (H10, confermata).
- Il limite di 8 settimane è provvisorio (H3).
- Il numero di Turni e i loro orari sono fissi per ora.

## Linguaggio comune
Termini di questo contesto, aggiunti o aggiornati in `docs/GLOSSARY.md`:
- Annullamento, Disdetta, Gestore, Giornata chiusa, Ospite, Partecipante, Passeggiata, Prenotazione, Rimozione di un partecipante, Turno; aggiornato Istruttore (guida anche le passeggiate).

```mermaid
flowchart LR
    subgraph P["Principale"]
        CP["Prenotazione passeggiate"]
    end
    SF1["Separato sfiorato: Pagamenti"] -. "futuro: caparra" .-> CP
    SF2["Separato sfiorato: Lezioni e Allievi"] -. "Istruttori in comune" .- CP
    CP -- "Prenotazione confermata, Passeggiata annullata" --> SUP1["Supporto: Invio messaggi"]
    SUP2["Supporto: Calendario festività"] -.-> CP
    SUP3["Supporto: Accesso del personale"] -.-> CP
```
