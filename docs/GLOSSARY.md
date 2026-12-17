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

**Istruttore** (`Istruttore`)
: Persona abilitata a tenere lezioni.

## Attività e accordi

**Lezione** (`Lezione`)
: Sessione di equitazione con data, ora, durata, campo, istruttore, uno o più allievi e i cavalli assegnati.
_Da chiarire:_ lezione individuale e lezione di gruppo sono lo stesso concetto?

**Fida** (`Fida`)
: Accordo con cui un proprietario concede l'uso esclusivo del proprio cavallo a un'altra persona (il "fidatario"), che ne sostiene i costi.

**Mezza Fida** (`MezzaFida`)
: Variante della Fida con uso condiviso e costi ripartiti: tipicamente giorni della settimana alterni tra proprietario e fidatario.

## Termini da evitare

- "Utente" per indicare un allievo: usa **Allievo**.
- "Stalla" come sinonimo di Scuderia: usa **Scuderia**.
