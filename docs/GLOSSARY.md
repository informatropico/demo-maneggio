# Glossario: Ubiquitous Language del maneggio

Prima bozza. I termini sono in italiano, nel codice si usa l'identificatore indicato.
Termine nuovo o ambiguo? Aggiornalo qui **prima** di scrivere codice.

## Luoghi e strutture

**Maneggio** (`Maneggio`)
: Il centro ippico che usa il gestionale. Contiene una o più scuderie, campi e servizi.

**Scuderia** (`Scuderia`)
: Edificio o area che raggruppa i box. Un maneggio ha una o più scuderie.

**Box** (`Box`)
: Singolo alloggio di un cavallo in una scuderia. Ospita al più un cavallo alla volta.
_Da chiarire:_ esistono paddock o box condivisi?

**Campo** (`Campo`)
: Area di lavoro (campo coperto, campo esterno, tondino) in cui si svolgono le lezioni.

## Animali

**Cavallo** (`Cavallo`)
: Equide gestito dal maneggio. Ha un proprietario, un eventuale box assegnato e una disponibilità per le lezioni.
_Nota:_ include anche i pony; distinguerli solo se cambiano le regole di business.

**Proprietario** (`Proprietario`)
: Persona (o il maneggio stesso) titolare del cavallo.

**Pensione** (`Pensione`)
: Contratto con cui un proprietario esterno affida il cavallo al maneggio (box, alimentazione, cura) dietro canone.

## Persone

**Allievo** (`Allievo`)
: Persona che segue lezioni presso il maneggio. Ha un livello di esperienza.

**Gestore** (`Gestore`)
: Titolare del maneggio. Chiude le giornate, annulla le passeggiate e incassa i pagamenti. Ha un account.
_Contesto:_ passeggiata. _Da evitare:_ "proprietario del maneggio", "titolare".

**Istruttore** (`Istruttore`)
: Persona abilitata a tenere lezioni e a guidare le passeggiate. Il giorno della passeggiata accoglie i partecipanti e assegna i cavalli.

**Ospite** (`Ospite`)
: Persona senza account che fa una prenotazione per una passeggiata. Ha almeno 16 anni, partecipa sempre e lascia telefono ed email. Non è un Allievo.
_Contesto:_ passeggiata. _Da evitare:_ "utente", "guest", "cliente".

**Personale** (`Account`, `Ruolo`)
: Gestore e Istruttori, cioè chi accede alla piattaforma con il proprio account. Il ruolo (Gestore o Istruttore) decide che cosa si può fare: per esempio solo il Gestore annulla una passeggiata.
_Contesto:_ passeggiata. _Nota:_ l'Ospite non ha account.

**Partecipante** (`Partecipante`)
: Persona che va a cavallo in una passeggiata nell'ambito di una prenotazione, Ospite compreso. Se ne conoscono nome, cognome e data di nascita.
_Contesto:_ passeggiata.

## Attività e accordi

**Lezione** (`Lezione`)
: Sessione di equitazione con data, ora, durata, campo, istruttore, uno o più allievi e i cavalli assegnati.
_Da chiarire:_ lezione individuale e lezione di gruppo sono lo stesso concetto?

**Fida** (`Fida`)
: Accordo con cui un proprietario concede l'uso esclusivo del proprio cavallo a un'altra persona (il "fidatario"), che ne sostiene i costi.

**Mezza Fida** (`MezzaFida`)
: Variante della Fida con uso condiviso e costi ripartiti: tipicamente giorni della settimana alterni tra proprietario e fidatario.

## Passeggiate

**Annullamento** (`Annullamento`)
: Decisione del Gestore di non far svolgere una passeggiata. Riguarda tutte le prenotazioni della passeggiata; gli Ospiti vengono avvisati.
_Contesto:_ passeggiata. _Da evitare:_ "cancellazione".

**Disdetta** (`Disdetta`)
: Rinuncia dell'Ospite a tutta la propria prenotazione, fatta con il link personale fino all'inizio della passeggiata. I posti tornano liberi.
_Contesto:_ passeggiata. _Da evitare:_ "cancellazione", "annullamento" (riservato al Gestore).

**Informativa** (`informativa_accettata`)
: Testo sul trattamento dei dati personali che l'Ospite accetta, per sé e per gli altri partecipanti, prima di fare una prenotazione. Il testo lo fornisce il Gestore.
_Contesto:_ passeggiata. _Da evitare:_ "privacy", "consenso".

**Giornata chiusa** (`GiornataChiusa`)
: Sabato o domenica in cui il Gestore decide di non fare passeggiate. Non si può prenotare; le passeggiate già prenotate vengono annullate. Diversa dalle festività italiane, escluse in automatico.
_Contesto:_ passeggiata. _Da evitare:_ "chiusura straordinaria".

**Link personale** (`link`)
: Indirizzo segreto e non prevedibile che l'Ospite riceve con la conferma della prenotazione. Senza account, dà accesso solo alla propria prenotazione e permette la Disdetta. Il sistema ne conserva solo l'impronta.
_Contesto:_ passeggiata. _Da evitare:_ "codice di prenotazione".

**Passeggiata** (`Passeggiata`)
: Uscita a cavallo aperta a tutti, di qualsiasi livello, in una data e in un turno precisi (es. "sabato 9 gennaio, turno delle 9:00"). Ha al massimo 8 partecipanti. Non è una Lezione.
_Contesto:_ passeggiata. _Da evitare:_ "passeggiata di prova", "evento".

**Posti liberi** (`posti_liberi`)
: 8 meno i partecipanti delle prenotazioni confermate di una passeggiata. Una passeggiata annullata non ha posti liberi; una con 0 posti liberi è completa.
_Contesto:_ passeggiata.

**Prenotazione** (`Prenotazione`)
: Riserva confermata con cui un Ospite occupa da 1 a 8 posti in una passeggiata, per sé e per altri partecipanti. Si fa fino alla mezzanotte del giorno prima e al massimo 8 settimane in anticipo.
_Contesto:_ passeggiata.

**Rimozione di un partecipante** (`RimozionePartecipante`)
: L'Ospite toglie un singolo partecipante, diverso da sé, dalla propria prenotazione. Il posto torna libero.
_Contesto:_ passeggiata.

**Turno** (`Turno`)
: Fascia oraria fissa in cui si svolgono le passeggiate: 9:00–10:30 oppure 11:00–12:30, il sabato e la domenica.
_Contesto:_ passeggiata. _Da evitare:_ "slot".

## Termini da evitare

- "Utente" per indicare un allievo: usa **Allievo**.
- "Stalla" come sinonimo di Scuderia: usa **Scuderia**.
- "Utente" o "guest" per chi prenota una passeggiata: usa **Ospite**.
- "Proprietario del maneggio": usa **Gestore** (il **Proprietario** è il titolare di un cavallo).
- "Cancellazione": usa **Disdetta** (Ospite) o **Annullamento** (Gestore).
- "Slot": usa **Turno**.
