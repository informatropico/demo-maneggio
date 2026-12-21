# Intent: Passeggiata, Walking Skeleton

_Ultimo aggiornamento: 2026-12-21_

**Origine**: `docs/discovery/passeggiata/04-story-map.md`, Slice 1, storie PASS-S1.1, PASS-S1.2, PASS-S1.3, PASS-S1.4, PASS-S1.5, PASS-S1.6

## Problema
Oggi il Gestore raccoglie a mano le Prenotazioni delle Passeggiate del weekend, via WhatsApp e telefono, e tiene il conto dei posti da solo. Gli Istruttori scoprono chi viene da un calendario condiviso. Ogni Prenotazione, Disdetta o Annullamento passa dal Gestore, con il rischio di superare gli 8 Partecipanti o di non avvisare qualcuno.

## Risultato atteso
L'Ospite, senza account, prenota da solo una Passeggiata, riceve la conferma e può disdire. Il Gestore non deve più gestire a mano le Prenotazioni del caso normale. Gestore e Istruttori sanno sempre chi parteciperà a ogni Passeggiata.

Criteri di successo (osservabili, verificabili con un sì o un no):
- L'Ospite vede le Passeggiate dei prossimi sabati e domeniche, nei 2 Turni (9:00–10:30 e 11:00–12:30), con i posti liberi di ciascuna (PASS-S1.1).
- L'Ospite fa una Prenotazione con i propri dati (telefono ed email) e quelli di ogni Partecipante (nome, cognome, data di nascita), sé compreso; se i posti bastano la Prenotazione è confermata subito (PASS-S1.2).
- Una Passeggiata non supera mai 8 Partecipanti: se i posti non bastano, la Prenotazione è rifiutata per intero (PASS-S1.2).
- Dopo la Prenotazione, l'Ospite riceve via email la conferma scritta con il link personale (PASS-S1.3).
- Dal link personale, l'Ospite fa la Disdetta di tutta la Prenotazione e i posti tornano subito liberi (PASS-S1.4).
- Il Gestore annulla una Passeggiata: i posti non sono più prenotabili e ogni Ospite prenotato riceve un avviso via email (PASS-S1.5).
- Gestore e Istruttori, solo con il proprio account, consultano l'elenco dei Partecipanti di una Passeggiata; senza account l'elenco non è visibile (PASS-S1.6).

## Utenti e sistemi coinvolti
- **Ospite**: prenota, riceve la conferma, fa la Disdetta. Non ha account.
- **Gestore**: annulla le Passeggiate e consulta l'elenco dei Partecipanti. Ha un account.
- **Istruttore**: consulta l'elenco dei Partecipanti. Ha un account.
- **Invio messaggi** (supporto): recapita via email all'Ospite la conferma con il link personale e l'avviso di Annullamento.
- **Accesso del personale** (supporto): riconosce Gestore e Istruttori.

## Vincoli
- Nessun vincolo non tecnico indicato per ora.

## Fuori ambito
- Pagamento e caparra.
- Assegnazione di cavalli e pony e decisione sull'accompagnatore per i bambini sotto i 10 anni: la prendono gli Istruttori il giorno stesso.
- Registrazione delle presenze e mancate presentazioni.
- Avvisi al Gestore per nuove Prenotazioni o Disdette.
- Account e registrazione dell'Ospite.
- Tutte le regole e le funzioni delle Slice 2 e 3, elencate sotto.

### Fette successive (candidate)
- PASS-S2.1 Le festività italiane sono escluse in automatico.
- PASS-S2.2 Sono prenotabili solo le Passeggiate fino a 8 settimane in avanti e fino alla mezzanotte del giorno prima.
- PASS-S2.3 La Prenotazione è rifiutata se l'Ospite ha meno di 16 anni.
- PASS-S2.4 Se i posti non bastano, l'Ospite vede quanti ne restano e può togliere Partecipanti o scegliere un altro Turno.
- PASS-S2.5 L'Ospite fa la Rimozione di un partecipante diverso da sé dal link personale.
- PASS-S2.6 Disdetta e Rimozione di un partecipante sono possibili solo fino all'inizio della Passeggiata.
- PASS-S2.7 Il Gestore chiude una Giornata, con Annullamento delle sue Passeggiate e avviso agli Ospiti.
- PASS-S2.8 L'elenco dei Partecipanti evidenzia i bambini sotto i 10 anni.
- PASS-S2.9 Il Gestore consulta tutte le Prenotazioni dei prossimi weekend in un'unica vista.
- PASS-S3.1–PASS-S3.8 (Parcheggio): Turni modificabili, caparra, accompagnatore a terra, conferma via SMS o WhatsApp, regole sulla caparra, avvisi al Gestore, registro delle presenze, incasso. Non sono un impegno.

## Impatti su altri contesti
- Nessun altro contesto da confrontare: in `docs/discovery/` c'è solo il contesto Passeggiata.

## Questioni aperte
- Senza PASS-S2.1, nella Slice 1 le Passeggiate dei sabati e delle domeniche festivi sono prenotabili? Il Gestore le annulla a mano con PASS-S1.5?
- Senza PASS-S2.2, quanto in avanti si vedono e si prenotano le Passeggiate nella Slice 1? Fino a quando, prima dell'inizio, si può prenotare?
- Senza PASS-S2.3, nella Slice 1 si chiede comunque la data di nascita dell'Ospite? Si controlla che l'Ospite sia tra i Partecipanti (responsabilità del canvas)?
- Senza PASS-S2.6, fino a quando è possibile la Disdetta nella Slice 1? Anche dopo l'inizio della Passeggiata?
- Con posti insufficienti, che cosa vede l'Ospite nella Slice 1 oltre al rifiuto (PASS-S2.4 aggiunge i posti rimasti)?
- Una Passeggiata annullata resta visibile all'Ospite come annullata o scompare dall'elenco delle prenotabili?
- Come ottengono l'account Gestore e Istruttori nella Slice 1 (chi lo crea)?
- Il limite di 8 settimane è provvisorio (H3): da rivedere prima di PASS-S2.2.
