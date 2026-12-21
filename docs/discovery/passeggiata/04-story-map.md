# Story Map: Passeggiata

_Ultimo aggiornamento: 2026-12-18 · Fonti: 01-domain-story.md, 02-event-storming.md, 03-context-canvas.md · Stato: validato_

## Backbone
1. **Scegliere la passeggiata**: vedere le Passeggiate prenotabili, vedere i posti liberi di ogni Turno
2. **Prenotare**: inserire i propri dati, aggiungere i Partecipanti, inviare la Prenotazione
3. **Ricevere la conferma**: ricevere la conferma scritta con il link personale
4. **Gestire la propria prenotazione**: Disdetta, Rimozione di un partecipante
5. **Gestire il calendario**: Annullamento di una Passeggiata, Giornata chiusa
6. **Preparare la passeggiata**: consultare l'elenco dei Partecipanti

## Matrice
Colonne: le attività del Backbone. Righe: le slice. In ogni cella, le storie con il loro identificativo; `—` se la slice non tocca quell'attività (non ammesso in Slice 1).

| Slice | Scegliere la passeggiata | Prenotare | Ricevere la conferma | Gestire la propria prenotazione | Gestire il calendario | Preparare la passeggiata |
|---|---|---|---|---|---|---|
| **Slice 1: Walking Skeleton** | PASS-S1.1 L'Ospite vede le Passeggiate dei prossimi sabati e domeniche, nei 2 Turni, con i posti liberi | PASS-S1.2 L'Ospite fa una Prenotazione con i propri dati e quelli degli altri Partecipanti; è confermata subito se i posti bastano, senza mai superare 8 Partecipanti | PASS-S1.3 L'Ospite riceve via email la conferma scritta con il link personale | PASS-S1.4 L'Ospite fa la Disdetta della Prenotazione dal link personale e i posti tornano liberi | PASS-S1.5 Il Gestore annulla una Passeggiata e gli Ospiti prenotati ricevono un avviso via email | PASS-S1.6 Gestore e Istruttori, con il loro account, consultano l'elenco dei Partecipanti di una Passeggiata |
| **Slice 2: Release Operativa v1** | PASS-S2.1 Le festività italiane sono escluse in automatico<br>PASS-S2.2 Sono prenotabili solo le Passeggiate fino a 8 settimane in avanti e fino alla mezzanotte del giorno prima | PASS-S2.3 La Prenotazione è rifiutata se l'Ospite ha meno di 16 anni<br>PASS-S2.4 Se i posti non bastano, l'Ospite vede quanti ne restano e può togliere Partecipanti o scegliere un altro Turno | — | PASS-S2.5 L'Ospite fa la Rimozione di un partecipante diverso da sé dal link personale<br>PASS-S2.6 Disdetta e Rimozione di un partecipante sono possibili solo fino all'inizio della Passeggiata | PASS-S2.7 Il Gestore chiude una Giornata: non è più prenotabile e le sue Passeggiate con Prenotazioni vengono annullate, con avviso agli Ospiti | PASS-S2.8 L'elenco dei Partecipanti evidenzia i bambini sotto i 10 anni<br>PASS-S2.9 Il Gestore consulta tutte le Prenotazioni dei prossimi weekend in un'unica vista |
| **Slice 3: Parcheggio** | PASS-S3.1 Turni, orari e finestra di prenotazione modificabili dal Gestore | PASS-S3.2 Caparra al momento della Prenotazione<br>PASS-S3.3 L'Ospite è un accompagnatore che resta a terra e non conta tra i Partecipanti | PASS-S3.4 Conferma anche via SMS o WhatsApp | PASS-S3.5 Regole su Disdette e mancate presentazioni legate alla caparra | PASS-S3.6 Avvisi al Gestore per nuove Prenotazioni e Disdette | PASS-S3.7 Registro delle presenze<br>PASS-S3.8 Registrazione dell'incasso a fine Passeggiata |

## Note sulle slice
- **Slice 1**: è il percorso più sottile che attraversa tutte le attività. L'Ospite prenota, riceve la conferma e può disdire; il Gestore può annullare; Gestore e Istruttori vedono chi viene. Già così sostituisce WhatsApp, telefono e calendario condiviso nel caso normale. Il limite di 8 Partecipanti resta qui perché senza di esso il calendario non è affidabile nemmeno nel caso normale. L'accesso di Gestore e Istruttori serve fin da subito, perché l'elenco contiene dati personali.
- **Slice 2**: aggiunge le regole emerse negli Hotspot (H2–H5, H9, H10) e i casi alternativi del passo 1, cioè quello che serve per usare la piattaforma ogni weekend senza che il Gestore debba intervenire a mano.
- **Slice 3**: idee future citate durante la discovery (caparra, accompagnatore a terra, pagamenti) e funzioni escluse esplicitamente per ora (H6 avvisi al Gestore, H8 incasso). Non sono un impegno.

## Promozione a feature
Aggiornata da `sdlc-intent` quando una slice diventa una feature.
- PASS-S1.1, PASS-S1.2, PASS-S1.3, PASS-S1.4, PASS-S1.5, PASS-S1.6 → docs/features/passeggiata-walking-skeleton/
