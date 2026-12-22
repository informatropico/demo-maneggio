# Context Map

_Ultimo aggiornamento: 2026-12-22_

Mappa sintetica di tutti i Bounded Context del progetto. La aggiorna `sdlc-discovery` al Passo 3 di ogni contesto: ognuno corregge la propria riga e le relazioni che lo toccano, e le righe degli altri contesti cambiano solo con la conferma dell'utente.

I contesti senza prefisso non hanno ancora una Discovery: la loro riga viene dal canvas di Passeggiata e va rivista quando li si esplora.

## Contesti
- **Passeggiata** (`PASS`) · Supporting · Prenotazione in autonomia delle Passeggiate del weekend da parte degli Ospiti, senza account · [canvas](passeggiata/03-context-canvas.md)
- **Lezioni e Allievi** (prefisso da assegnare) · Core (da confermare) · Lezioni con Istruttori, Allievi, Campi e Cavalli · canvas non ancora presente
- **Pagamenti** (prefisso da assegnare) · Generic · Incassi e, in futuro, caparra delle Prenotazioni · canvas non ancora presente
- **Invio messaggi** (Supporto) · Generic · Recapita all'Ospite la conferma con il link personale e l'avviso di Annullamento
- **Calendario delle festività italiane** (Supporto) · Generic · Dice quali sabati e domeniche sono festivi
- **Accesso del personale** (Supporto) · Generic · Riconosce Gestore e Istruttori e il loro Ruolo

## Relazioni
- **Calendario delle festività (upstream) → PASS (downstream)**
  - **Cosa scorre**: elenco delle festività italiane
  - **Traduzione / attrito**: una festività non è una Giornata chiusa. La prima esclude le Passeggiate in automatico; la seconda la decide il Gestore e può portare a un Annullamento.
- **Accesso del personale (upstream) → PASS (downstream)**
  - **Cosa scorre**: identità della persona del Personale e il suo Ruolo (Gestore o Istruttore)
  - **Traduzione / attrito**: per Accesso esistono "account" e "ruolo", per PASS esistono Gestore e Istruttore. L'Ospite non ha account e accede solo alla propria Prenotazione con il link personale.
- **PASS (upstream) → Invio messaggi (downstream)**
  - **Cosa scorre**: Prenotazione confermata (con il link personale) e Passeggiata annullata
  - **Traduzione / attrito**: Invio messaggi conosce solo destinatari e indirizzi, non Ospiti. L'esito torna a PASS: un invio non riuscito non annulla la Prenotazione. Il Gestore vede quali avvisi di Annullamento non sono arrivati e contatta lui quegli Ospiti.
- **PASS ↔ Lezioni e Allievi (nessuna direzione, per ora)**
  - **Cosa scorre**: niente. In comune hanno solo gli Istruttori.
  - **Traduzione / attrito**: la Passeggiata non è una Lezione e l'Ospite non è un Allievo. Da verificare nella Discovery di Lezioni: se nel weekend ci sono Lezioni, Istruttori e Cavalli diventano una risorsa contesa, quindi un possibile Hotspot bloccante.
- **Pagamenti → PASS (futuro, direzione da decidere)**
  - **Cosa scorre**: oggi niente, perché si paga alla fine fuori dalla piattaforma. In futuro la caparra versata.
  - **Traduzione / attrito**: le regole su Disdetta e mancate presentazioni dipenderanno dalla caparra. Va deciso quale contesto le fa rispettare.

## Hotspot bloccanti tra contesti
Solo gli identificativi: la domanda e la decisione stanno nei canvas.
- Nessuno: il canvas di Passeggiata non ne ha, e per ora non ci sono altri canvas con cui confrontarlo.

```mermaid
flowchart LR
    PASS["PASS · Passeggiata<br/>Supporting"]
    LEZ["Lezioni e Allievi<br/>Core (da confermare)"]
    PAG["Pagamenti<br/>Generic"]
    MSG["Invio messaggi<br/>Generic"]
    FES["Calendario festività<br/>Generic"]
    ACC["Accesso del personale<br/>Generic"]

    FES -- "festività" --> PASS
    ACC -- "Personale e Ruolo" --> PASS
    PASS -- "Prenotazione confermata,<br/>Passeggiata annullata" --> MSG
    PAG -. "futuro: caparra" .-> PASS
    LEZ -. "Istruttori in comune" .- PASS
```
