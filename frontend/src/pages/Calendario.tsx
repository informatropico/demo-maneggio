import { useEffect, useState } from "react";
import { caricaCalendario, type VoceCalendario } from "../api/passeggiate.ts";
import { descriviGiorno, descriviTurno, raggruppaPerWeekend } from "../logic/calendario.ts";
import { CAPIENZA } from "../logic/modulo.ts";
import { hashDi } from "../logic/navigazione.ts";

const POSTI = Array.from({ length: CAPIENZA }, (_, i) => i + 1);

type Stato =
  { tipo: "caricamento" } | { tipo: "pronto"; voci: VoceCalendario[] } | { tipo: "errore" };

export function Calendario() {
  const [stato, setStato] = useState<Stato>({ tipo: "caricamento" });

  useEffect(() => {
    const controller = new AbortController();
    caricaCalendario(controller.signal)
      .then((voci) => setStato({ tipo: "pronto", voci }))
      .catch(() => {
        if (!controller.signal.aborted) setStato({ tipo: "errore" });
      });
    return () => controller.abort();
  }, []);

  return (
    <section>
      <h1>Scegli la Passeggiata</h1>
      <p className="sottotitolo">
        Ogni sabato e domenica, 2 Turni. Al massimo {CAPIENZA} Partecipanti per Passeggiata. Si
        prenota fino a 8 settimane in anticipo.
      </p>
      {stato.tipo === "caricamento" && <p className="nota">Caricamento del calendario…</p>}
      {stato.tipo === "errore" && (
        <p className="avviso errore">Il calendario non è disponibile. Riprova tra poco.</p>
      )}
      {stato.tipo === "pronto" &&
        raggruppaPerWeekend(stato.voci).map((weekend) => (
          <div className="weekend" key={weekend.sabato}>
            <h2>Weekend di {descriviGiorno(weekend.sabato, false)}</h2>
            {weekend.passeggiate.map((voce) => (
              <VocePasseggiata key={`${voce.data}-${voce.turno}`} voce={voce} />
            ))}
          </div>
        ))}
    </section>
  );
}

function VocePasseggiata({ voce }: { voce: VoceCalendario }) {
  const prenotabile = voce.stato === "prenotabile";
  const contenuto = (
    <>
      <span>
        <span className="quando">{descriviGiorno(voce.data, false)}</span>
        <br />
        <span className="nota">Turno {descriviTurno(voce.inizio, voce.fine)}</span>
      </span>
      <StatoPosti voce={voce} />
    </>
  );
  if (!prenotabile) {
    return (
      <div className="passeggiata disattiva" aria-disabled="true">
        {contenuto}
      </div>
    );
  }
  return (
    <a
      className="passeggiata"
      href={hashDi({ pagina: "prenota", data: voce.data, turno: voce.turno })}
    >
      {contenuto}
    </a>
  );
}

function StatoPosti({ voce }: { voce: VoceCalendario }) {
  if (voce.stato === "annullata") return <span className="etichetta annullata">annullata</span>;
  if (voce.stato === "iniziata") return <span className="etichetta grigia">già iniziata</span>;
  if (voce.stato === "completa") return <span className="etichetta grigia">completa</span>;
  return (
    <span className="posti">
      {voce.posti_liberi} posti liberi su {CAPIENZA}
      <span className="barra-posti" aria-hidden="true">
        {POSTI.map((posto) => (
          <i key={posto} className={posto <= voce.posti_liberi ? "" : "occupato"} />
        ))}
      </span>
    </span>
  );
}
