import { useEffect, useState } from "react";
import { caricaPrenotazione, type DettaglioPrenotazione, disdici } from "../api/passeggiate.ts";
import { descriviPasseggiata, fineTurno } from "../logic/calendario.ts";
import { hashDi } from "../logic/navigazione.ts";
import { ElencoPartecipanti } from "./Prenota.tsx";

type Stato =
  | { tipo: "caricamento" }
  | { tipo: "non-trovata" }
  | { tipo: "errore" }
  | { tipo: "pronta"; prenotazione: DettaglioPrenotazione };

const ETICHETTE = {
  confermata: "Confermata",
  disdetta: "Disdetta",
  annullata: "Annullata dal Gestore",
} as const;

const MOTIVI: Record<string, string> = {
  gia_disdetta: "La Prenotazione è già disdetta.",
  passeggiata_annullata: "La Passeggiata è stata annullata dal Gestore: non c'è niente da disdire.",
  passeggiata_iniziata: "La Passeggiata è già iniziata: la Disdetta non è più possibile.",
  link_non_valido: "Link personale non valido.",
};

export function LinkPersonale({ link }: { link: string }) {
  const [stato, setStato] = useState<Stato>({ tipo: "caricamento" });
  const [avviso, setAvviso] = useState<{ tipo: "successo" | "errore"; testo: string } | null>(null);
  const [conferma, setConferma] = useState(false);

  useEffect(() => {
    const controller = new AbortController();
    caricaPrenotazione(link, controller.signal)
      .then((p) => setStato(p ? { tipo: "pronta", prenotazione: p } : { tipo: "non-trovata" }))
      .catch(() => {
        if (!controller.signal.aborted) setStato({ tipo: "errore" });
      });
    return () => controller.abort();
  }, [link]);

  async function faiDisdetta() {
    setConferma(false);
    const esito = await disdici(link);
    if (esito.ok) {
      setStato({ tipo: "pronta", prenotazione: esito.prenotazione });
      const posti = esito.prenotazione.partecipanti.length;
      setAvviso({
        tipo: "successo",
        testo: `Prenotazione disdetta: ${posti} ${posti === 1 ? "posto torna libero" : "posti tornano liberi"}.`,
      });
      return;
    }
    setAvviso({ tipo: "errore", testo: MOTIVI[esito.motivo] ?? "Disdetta non riuscita." });
    const aggiornata = await caricaPrenotazione(link);
    if (aggiornata) setStato({ tipo: "pronta", prenotazione: aggiornata });
  }

  if (stato.tipo === "caricamento") return <p className="nota">Caricamento…</p>;
  if (stato.tipo === "errore") {
    return (
      <p className="avviso errore">Non riusciamo a raggiungere il maneggio. Riprova tra poco.</p>
    );
  }
  if (stato.tipo === "non-trovata") {
    return (
      <section>
        <p className="avviso errore">Link personale non valido: nessuna Prenotazione trovata.</p>
        <a className="bottone secondario" href={hashDi({ pagina: "calendario" })}>
          Torna al calendario
        </a>
      </section>
    );
  }

  const p = stato.prenotazione;
  const { data, turno } = p.passeggiata;
  return (
    <section>
      <h1>La tua Prenotazione</h1>
      {avviso && (
        <p className={`avviso ${avviso.tipo}`} role="status">
          {avviso.testo}
        </p>
      )}
      <dl className="dettagli">
        <dt>Stato</dt>
        <dd>
          <strong>{ETICHETTE[p.stato]}</strong>
        </dd>
        <dt>Passeggiata</dt>
        <dd>{descriviPasseggiata(data, turno, fineTurno(turno))}</dd>
        <dt>Partecipanti</dt>
        <dd>
          <ElencoPartecipanti prenotazione={p} />
        </dd>
      </dl>
      {p.stato === "confermata" && !p.disdetta_possibile && (
        <p className="avviso informativo">
          La Passeggiata è già iniziata: la Disdetta non è più possibile.
        </p>
      )}
      {p.disdetta_possibile && !conferma && (
        <div className="azioni">
          <button type="button" className="bottone pericolo" onClick={() => setConferma(true)}>
            Disdici tutta la Prenotazione
          </button>
        </div>
      )}
      {conferma && (
        <div className="avviso informativo">
          <p>
            Vuoi davvero disdire la Prenotazione per {p.partecipanti.length}{" "}
            {p.partecipanti.length === 1 ? "Partecipante" : "Partecipanti"}? I posti tornano liberi
            per altri Ospiti.
          </p>
          <div className="azioni">
            <button type="button" className="bottone pericolo" onClick={faiDisdetta}>
              Sì, disdici
            </button>
            <button type="button" className="bottone secondario" onClick={() => setConferma(false)}>
              No, tieni la Prenotazione
            </button>
          </div>
        </div>
      )}
      {p.disdetta_possibile && (
        <p className="nota">
          La Disdetta riguarda tutta la Prenotazione. Per ora non si può togliere un solo
          Partecipante.
        </p>
      )}
      <div className="azioni">
        <a className="bottone secondario" href={hashDi({ pagina: "calendario" })}>
          Torna al calendario
        </a>
      </div>
    </section>
  );
}
