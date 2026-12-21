# Spec: Passeggiata, Walking Skeleton

_Ultimo aggiornamento: 2026-12-21 · Fonte: docs/features/passeggiata-walking-skeleton/intent.md · Stato: approvata, aggiornata dopo la review del 2026-12-21_

_Storie di origine: PASS-S1.1, PASS-S1.2, PASS-S1.3, PASS-S1.4, PASS-S1.5, PASS-S1.6_

_Glossario verificato: 2026-12-21 · Cross-Context verificato: 2026-12-21, nessun altro contesto_

## Contesto
Oggi il Gestore raccoglie a mano, via WhatsApp e telefono, le Prenotazioni delle Passeggiate del weekend, e gli Istruttori seguono un calendario condiviso. Con questa fetta l'Ospite, senza account, prenota da solo, riceve la conferma e può fare la Disdetta. Il Gestore può annullare una Passeggiata, e Gestore e Istruttori consultano l'elenco dei Partecipanti con il proprio account.

## Example Map

**Storia**:
- Come **Ospite**, voglio vedere le Passeggiate dei prossimi weekend con i posti liberi, prenotare per me e per gli altri Partecipanti, ricevere la conferma e poter fare la Disdetta, per organizzare la passeggiata da solo, senza passare dal Gestore via WhatsApp o telefono.
- Come **Gestore** e **Istruttore**, voglio annullare una Passeggiata (solo il Gestore) e consultare l'elenco dei Partecipanti, per sapere sempre chi viene senza tenere un calendario a mano.

Negli esempi, oggi è lunedì 21 dicembre 2026. Persone ed email sono inventate.

### Regola A: ogni sabato e domenica ci sono 2 Passeggiate, una per Turno, visibili fino a 8 settimane in avanti con i posti liberi (PASS-S1.1)
- Esempio A1: nessuna Prenotazione su sabato 9 gennaio 2027 → l'Ospite apre il calendario → vede la Passeggiata delle 9:00–10:30 e quella delle 11:00–12:30, ciascuna con 8 posti liberi.
- Esempio A2: domenica 10 gennaio, Turno delle 9:00, ha 2 Prenotazioni confermate da 3 e da 2 Partecipanti → l'Ospite apre il calendario → vede 3 posti liberi.
- Esempio A3: oggi è lunedì 21 dicembre 2026 → l'Ospite apre il calendario → l'ultimo weekend visibile è sabato 13 e domenica 14 febbraio 2027; sabato 20 febbraio non compare.
- Esempio A4: sabato 26 dicembre 2026 (Santo Stefano) → l'Ospite apre il calendario → le 2 Passeggiate compaiono e sono prenotabili; se il maneggio è chiuso, il Gestore le annulla (Regola G).
- Esempio A5: la Passeggiata di sabato 9 gennaio alle 11:00 è annullata → l'Ospite apre il calendario → la vede con la scritta "annullata" e senza posti prenotabili.

### Regola B: si prenota solo una Passeggiata non annullata, non ancora iniziata e dentro le 8 settimane (PASS-S1.1, PASS-S1.2)
- Esempio B1: la Passeggiata di sabato 9 gennaio alle 11:00 è annullata → l'Ospite prova a prenotarla → Prenotazione rifiutata: Passeggiata annullata.
- Esempio B2: domenica 3 gennaio alle 9:20 → l'Ospite prova a prenotare la Passeggiata delle 9:00 di quel giorno → Prenotazione rifiutata: Passeggiata già iniziata.
- Esempio B3: domenica 3 gennaio alle 8:55 → l'Ospite prenota la Passeggiata delle 9:00 di quel giorno, con posti liberi → Prenotazione confermata.
- Esempio B4: oggi è lunedì 21 dicembre 2026 → l'Ospite prova a prenotare sabato 20 febbraio 2027 → Prenotazione rifiutata: oltre le 8 settimane.

### Regola C: l'Ospite lascia telefono ed email, è sempre tra i Partecipanti, ogni Partecipante ha nome, cognome e data di nascita; da 1 a 8 Partecipanti; l'informativa sui dati personali è accettata (PASS-S1.2)
- Esempio C1: Laura Bianchi (nata il 12/03/1985, tel. 333 1234567, laura.bianchi@example.com) prenota per sé, per Marco Bianchi (nato il 04/07/1983) e Sofia Bianchi (nata il 22/05/2017), accettando l'informativa → Prenotazione da 3 Partecipanti.
- Esempio C2: l'Ospite inserisce 2 Partecipanti senza includere sé stesso → Prenotazione rifiutata: l'Ospite deve essere tra i Partecipanti.
- Esempio C3: l'Ospite non inserisce l'email → Prenotazione rifiutata: manca l'email.
- Esempio C4: l'Ospite inserisce 9 Partecipanti → Prenotazione rifiutata: massimo 8 Partecipanti.
- Esempio C5: l'Ospite compila tutto ma non accetta l'informativa → Prenotazione rifiutata: informativa non accettata.
- Esempio C6: Laura ha già una Prenotazione da 2 su sabato 9 gennaio alle 9:00 → ne fa un'altra da 1 sulla stessa Passeggiata con la stessa email → seconda Prenotazione confermata, con il suo link personale; occupa 3 posti in tutto.
- Esempio C7: Laura inserisce Sofia Bianchi (nata il 22/05/2017), che sabato 9 gennaio 2027 avrà 9 anni → accanto a Sofia compare "sotto i 10 anni", con l'avviso che può partecipare e che l'accompagnatore lo decide l'Istruttore il giorno stesso → la Prenotazione si conferma come le altre; l'avviso compare anche nella conferma e dal link personale.

### Regola D: una Passeggiata non supera mai 8 Partecipanti; se i posti bastano la Prenotazione è confermata subito, altrimenti è rifiutata per intero (PASS-S1.2)
- Esempio D1: sabato 9 gennaio alle 9:00 ha 5 posti liberi → Laura prenota per 3 → Prenotazione confermata; posti liberi 2.
- Esempio D2: 2 posti liberi → un Ospite prenota per 4 → Prenotazione rifiutata per intero: i posti non bastano; posti liberi ancora 2.
- Esempio D3: 2 posti liberi → due Ospiti prenotano quasi nello stesso istante, per 2 e per 1 → una Prenotazione confermata, l'altra rifiutata; la Passeggiata ha 8 Partecipanti, non 9.
- Esempio D4: Passeggiata senza Prenotazioni → un Ospite prenota per 8 → Prenotazione confermata; posti liberi 0.
- Esempio D5: 2 posti liberi → un Ospite prova a prenotare per 4 → Prenotazione rifiutata con "I posti non bastano: ne restano 2". Mentre compila il modulo, l'Ospite vede già quanti posti resterebbero dopo la sua Prenotazione, o che i suoi Partecipanti sono più dei posti liberi.

### Regola E: dopo ogni Prenotazione confermata l'Ospite riceve la conferma con il link personale (PASS-S1.3)
- Esempio E1: Laura conferma la Prenotazione C1 → vede subito a schermo la conferma con il link personale e riceve un'email a laura.bianchi@example.com con "sabato 9 gennaio 2027, 9:00–10:30", i 3 Partecipanti e il link personale.
- Esempio E2: Prenotazione rifiutata (come D2) → nessuna email.
- Esempio E3: l'email di conferma non viene recapitata (indirizzo sbagliato) → la Prenotazione resta confermata e i posti restano occupati; la conferma a schermo dice che l'email non è partita e invita a conservare il link personale.

### Regola F: con il link personale l'Ospite fa la Disdetta di tutta la Prenotazione, fino all'inizio della Passeggiata; i posti tornano liberi (PASS-S1.4)
- Esempio F1: Laura apre il link personale e disdice → Prenotazione disdetta; i posti liberi del Turno salgono da 2 a 5.
- Esempio F2: Laura riapre il link dopo la Disdetta → vede la Prenotazione disdetta e non può disdire di nuovo.
- Esempio F3: qualcuno apre un link personale inventato → non vede nessuna Prenotazione e non può disdire nulla.
- Esempio F4: sabato 9 gennaio alle 9:10 Laura prova a disdire la Prenotazione delle 9:00 → Disdetta rifiutata: Passeggiata già iniziata.
- Esempio F5: la Passeggiata di Laura è stata annullata → Laura apre il link personale → vede la Prenotazione annullata e non può disdire.

### Regola G: solo il Gestore annulla una Passeggiata non ancora iniziata; l'Annullamento è definitivo, riguarda tutte le Prenotazioni e avvisa ogni Ospite (PASS-S1.5)
- Esempio G1: domenica 10 gennaio alle 11:00 ha le Prenotazioni confermate di Laura e di Paolo Verdi → il Gestore la annulla → Laura e Paolo ricevono ciascuno un avviso via email; la Passeggiata non è più prenotabile.
- Esempio G2: il Gestore annulla una Passeggiata senza Prenotazioni → non più prenotabile; nessuna email.
- Esempio G3: un Istruttore prova ad annullare una Passeggiata → operazione rifiutata: solo il Gestore annulla.
- Esempio G4: sabato 9 gennaio alle 9:30 il Gestore prova ad annullare la Passeggiata delle 9:00 → operazione rifiutata: Passeggiata già iniziata.
- Esempio G5: una Passeggiata ha una Prenotazione confermata di Laura e una disdetta di Paolo → il Gestore la annulla → l'avviso arriva solo a Laura.
- Esempio G6: il Gestore prova ad annullare una Passeggiata già annullata → operazione rifiutata: già annullata.
- Esempio G7: domenica 10 gennaio alle 11:00 ha le Prenotazioni di Laura e di Paolo; l'avviso a Paolo non viene recapitato → l'Annullamento resta valido; il Gestore vede "1 Ospite avvisato via email" e il telefono e l'email di Paolo, da contattare a mano.

### Regola H: solo Gestore e Istruttori, con il proprio account, vedono l'elenco dei Partecipanti di una Passeggiata, raggruppati per Prenotazione, con i contatti dell'Ospite (PASS-S1.6)
- Esempio H1: un Istruttore accede e apre sabato 9 gennaio alle 9:00 → vede "Laura Bianchi (333 1234567, laura.bianchi@example.com): Laura Bianchi 12/03/1985, Marco Bianchi 04/07/1983, Sofia Bianchi 22/05/2017".
- Esempio H2: qualcuno senza account prova ad aprire l'elenco → accesso negato, nessun dato visibile.
- Esempio H3: l'elenco non mostra le Prenotazioni disdette né quelle delle Passeggiate annullate.

### Assunzioni
- La finestra delle 8 settimane (anticipata da PASS-S2.2) vale già nella Slice 1: sono visibili e prenotabili le Passeggiate con data da oggi a 56 giorni dopo oggi compreso. Resta provvisoria (H3).
- Nella Slice 1 le festività non sono escluse: le loro Passeggiate sono prenotabili e il Gestore le annulla a mano se il maneggio è chiuso (PASS-S2.1 arriva dopo).
- Nella Slice 1 si prenota fino all'inizio della Passeggiata (la scadenza a mezzanotte del giorno prima arriva con PASS-S2.2).
- La Disdetta è possibile fino all'inizio della Passeggiata (H10, anticipato da PASS-S2.6).
- L'inizio di una Passeggiata è l'ora di inizio del suo Turno (9:00 o 11:00).
- Gli account di Gestore e Istruttori sono predisposti fuori dalla piattaforma: nella Slice 1 non c'è gestione degli account.
- Una Passeggiata annullata resta visibile all'Ospite come annullata.
- L'Annullamento è definitivo e possibile solo prima dell'inizio della Passeggiata.
- Se l'email di conferma non viene recapitata, la Prenotazione resta confermata: l'Ospite ha già visto a schermo la conferma con il link personale.
- Lo stesso Ospite può fare più Prenotazioni indipendenti sulla stessa Passeggiata.
- L'età minima di 16 anni non si controlla nella Slice 1 (PASS-S2.3); la data di nascita si raccoglie comunque.
- L'avviso "sotto i 10 anni" all'Ospite è solo informativo: non blocca la Prenotazione e non decide l'accompagnatore, che resta fuori ambito. L'evidenza dei bambini sotto i 10 anni nell'elenco del personale resta in PASS-S2.8.
- L'Ospite vede quanti posti restano, nel modulo e nel rifiuto (anticipato da PASS-S2.4). Resta in PASS-S2.4 il percorso guidato dopo il rifiuto: togliere Partecipanti o scegliere un altro Turno.

## Requisiti funzionali (EARS)
Il sistema è "la piattaforma".

**Calendario**
- **R1** (Regola A): The piattaforma shall offrire ogni sabato e ogni domenica 2 Passeggiate, una nel Turno 9:00–10:30 e una nel Turno 11:00–12:30.
- **R2** (Regola A): When l'Ospite apre il calendario, the piattaforma shall mostrare le Passeggiate con data compresa tra oggi e 56 giorni dopo oggi, estremi inclusi.
- **R3** (Regola A): The piattaforma shall mostrare per ogni Passeggiata non annullata i posti liberi, pari a 8 meno i Partecipanti delle sue Prenotazioni confermate.
- **R4** (Regola A): While una Passeggiata è annullata, the piattaforma shall mostrarla nel calendario come annullata e senza posti prenotabili.

**Prenotazione**
- **R5** (Regola C): When l'Ospite prenota una Passeggiata, the piattaforma shall chiedere telefono ed email dell'Ospite e nome, cognome e data di nascita di ogni Partecipante, Ospite compreso.
- **R6** (Regola C): When l'Ospite prenota una Passeggiata, the piattaforma shall chiedere l'accettazione dell'informativa sul trattamento dei dati personali.
- **R7** (Regola C): If manca un dato richiesto o una data di nascita è nel futuro, then the piattaforma shall rifiutare la Prenotazione indicando quale dato correggere.
- **R8** (Regola C): If l'Ospite non è tra i Partecipanti, then the piattaforma shall rifiutare la Prenotazione.
- **R9** (Regola C): If la Prenotazione ha 0 Partecipanti o più di 8, then the piattaforma shall rifiutarla.
- **R10** (Regola C): If l'Ospite non accetta l'informativa, then the piattaforma shall rifiutare la Prenotazione.
- **R11** (Regola B): If la Passeggiata è annullata, then the piattaforma shall rifiutare la Prenotazione indicando che la Passeggiata è annullata.
- **R12** (Regola B): If la Passeggiata è già iniziata, then the piattaforma shall rifiutare la Prenotazione indicando che la Passeggiata è già iniziata.
- **R13** (Regola B): If la data della Passeggiata è oltre 56 giorni dopo oggi, then the piattaforma shall rifiutare la Prenotazione.
- **R14** (Regola D): When l'Ospite invia una Prenotazione valida e i posti liberi sono almeno quanti i suoi Partecipanti, the piattaforma shall confermarla subito.
- **R15** (Regola D): If i posti liberi sono meno dei Partecipanti, then the piattaforma shall rifiutare la Prenotazione per intero, senza occupare posti, indicando che i posti non bastano e quanti posti liberi restano.
- **R16** (Regola D): The piattaforma shall impedire che una Passeggiata superi 8 Partecipanti, anche quando più Prenotazioni arrivano nello stesso istante.
- **R31** (Regola D): While l'Ospite compila la Prenotazione, the piattaforma shall mostrare quanti posti liberi resterebbero dopo la sua Prenotazione, o che i Partecipanti superano i posti liberi.
- **R32** (Regola C): While mostra all'Ospite i Partecipanti (modulo, conferma, link personale), the piattaforma shall segnalare, solo a titolo informativo, chi il giorno della Passeggiata avrà meno di 10 anni, ricordando che l'accompagnatore lo decide l'Istruttore il giorno stesso.

**Conferma**
- **R17** (Regola E): When una Prenotazione è confermata, the piattaforma shall mostrare subito all'Ospite la conferma con il link personale.
- **R18** (Regola E): When una Prenotazione è confermata, the piattaforma shall inviare all'email dell'Ospite la conferma con data, Turno, Partecipanti e link personale.
- **R19** (Regola E): If l'email di conferma non viene recapitata, then the piattaforma shall mantenere la Prenotazione confermata e dire all'Ospite, nella conferma a schermo, che l'email non è partita.

**Disdetta**
- **R20** (Regola F): When l'Ospite apre il link personale, the piattaforma shall mostrare la sua Prenotazione con Passeggiata, Partecipanti e stato (confermata, disdetta o annullata).
- **R21** (Regola F): When l'Ospite chiede la Disdetta dal link personale prima dell'inizio della Passeggiata, the piattaforma shall disdire tutta la Prenotazione e liberare subito tutti i suoi posti.
- **R22** (Regola F): If la Prenotazione è già disdetta o annullata, then the piattaforma shall rifiutare la Disdetta.
- **R23** (Regola F): If la Passeggiata è già iniziata, then the piattaforma shall rifiutare la Disdetta.
- **R24** (Regola F): If il link personale non corrisponde a nessuna Prenotazione, then the piattaforma shall non mostrare alcuna Prenotazione.

**Annullamento**
- **R25** (Regola G): When il Gestore annulla una Passeggiata non ancora iniziata, the piattaforma shall annullare tutte le sue Prenotazioni confermate e renderla non prenotabile.
- **R26** (Regola G): When una Passeggiata viene annullata, the piattaforma shall inviare un avviso via email a ogni Ospite con una Prenotazione confermata su quella Passeggiata.
- **R33** (Regola G): If un avviso di Annullamento non viene recapitato, then the piattaforma shall mantenere l'Annullamento e mostrare al Gestore telefono ed email degli Ospiti da avvisare a mano, senza contarli tra gli avvisati.
- **R27** (Regola G): If chi chiede l'Annullamento non è il Gestore, then the piattaforma shall rifiutarlo.
- **R28** (Regola G): If la Passeggiata è già iniziata o già annullata, then the piattaforma shall rifiutare l'Annullamento.

**Elenco dei Partecipanti**
- **R29** (Regola H): While Gestore o Istruttore hanno effettuato l'accesso con il proprio account, the piattaforma shall mostrare per ogni Passeggiata l'elenco dei Partecipanti delle Prenotazioni confermate, raggruppati per Prenotazione, con nome, cognome e data di nascita di ognuno e telefono ed email dell'Ospite.
- **R30** (Regola H): If chi apre l'elenco non ha effettuato l'accesso come Gestore o Istruttore, then the piattaforma shall negare l'accesso senza mostrare dati.

## Casi limite e requisiti non funzionali
- **N1**: Il link personale non è prevedibile: conoscere il proprio link non permette di ricavare quello di un'altra Prenotazione.
- **N2**: Con il link personale l'Ospite vede solo la propria Prenotazione; i dati degli altri Ospiti e Partecipanti sono visibili solo a Gestore e Istruttori.
- **N3**: Tutte le date e gli orari sono nell'ora italiana, compresi i giorni di cambio tra ora solare e ora legale.
- **N4**: Il limite delle 8 settimane si calcola sul giorno di oggi in ora italiana: al passaggio della mezzanotte compare un nuovo giorno in fondo al calendario.
- **N5**: Una Prenotazione rifiutata non lascia traccia sui posti liberi né invia email.
- **N6**: Calendario, Prenotazione e link personale sono utilizzabili da smartphone.

## Impatti su altri contesti
- Nessun altro contesto da confrontare: in `docs/discovery/` c'è solo il contesto Passeggiata.

## Questioni aperte
- Testo dell'informativa sul trattamento dei dati personali: lo fornisce il Gestore. Non blocca la spec, serve prima dell'uso reale.
- Il limite delle 8 settimane è provvisorio (H3): da rivedere con il Gestore prima di PASS-S2.2.

## Variazioni dopo la review
Review del 2026-12-21, sull'implementazione della Slice 1. Decisioni prese con l'utente.
- **Tenuti e registrati**: l'avviso "sotto i 10 anni" all'Ospite (C7, R32) e i posti rimasti nel modulo e nel rifiuto (D5, R15, R31). Erano già implementati ma non tracciati.
- **Aggiunti**: la conferma a schermo dice se l'email non è partita (E3, R19); il Gestore vede gli avvisi di Annullamento non recapitati (G7, R33).
