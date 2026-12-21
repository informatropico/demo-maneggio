import { type FormEvent, useEffect, useRef, useState } from "react";
import {
  caricaCalendario,
  type ErroreApi,
  type PrenotazioneConfermata,
  prenota,
  type VoceCalendario,
} from "../api/passeggiate.ts";
import {
  dataBreve,
  descriviPasseggiata,
  fineTurno,
  motivoNonPrenotabile,
} from "../logic/calendario.ts";
import {
  type Bozza,
  bozzaVuota,
  CAPIENZA,
  corpoDellaRichiesta,
  erroriDelCampo,
  etaAlGiorno,
  messaggioDi,
  riepilogoPosti,
  sottoI10Anni,
} from "../logic/modulo.ts";
import { hashDi } from "../logic/navigazione.ts";

type Props = { data: string; turno: string };

type StatoPasseggiata =
  | { tipo: "caricamento" }
  | { tipo: "errore" }
  | { tipo: "pronta"; voce: VoceCalendario | undefined };

export function Prenota({ data, turno }: Props) {
  const [passeggiata, setPasseggiata] = useState<StatoPasseggiata>({ tipo: "caricamento" });
  const [bozza, setBozza] = useState<Bozza>(bozzaVuota);
  const [errori, setErrori] = useState<ErroreApi[]>([]);
  const [postiLiberiRifiuto, setPostiLiberiRifiuto] = useState<number | null>(null);
  const [invio, setInvio] = useState(false);
  const [problemaDiRete, setProblemaDiRete] = useState(false);
  const [confermata, setConfermata] = useState<PrenotazioneConfermata | null>(null);
  const prossimaChiave = useRef(1);
  const riepilogoErrori = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const controller = new AbortController();
    caricaCalendario(controller.signal)
      .then((voci) =>
        setPasseggiata({
          tipo: "pronta",
          voce: voci.find((v) => v.data === data && v.turno === turno),
        }),
      )
      .catch(() => {
        if (!controller.signal.aborted) setPasseggiata({ tipo: "errore" });
      });
    return () => controller.abort();
  }, [data, turno]);

  if (confermata) return <Conferma prenotazione={confermata} />;

  const descrizione = descriviPasseggiata(data, turno, fineTurno(turno));
  const tornaAlCalendario = <a href={hashDi({ pagina: "calendario" })}>← Torna al calendario</a>;

  if (passeggiata.tipo === "caricamento") return <p className="nota">Caricamento…</p>;
  if (passeggiata.tipo === "errore") {
    return (
      <section>
        {tornaAlCalendario}
        <p className="avviso errore">Non riusciamo a raggiungere il maneggio. Riprova tra poco.</p>
      </section>
    );
  }
  const { voce } = passeggiata;
  const motivo = motivoNonPrenotabile(voce);
  if (voce === undefined || motivo !== null) {
    return (
      <section>
        {tornaAlCalendario}
        <h1>Prenotazione</h1>
        <p className="sottotitolo">{descrizione}</p>
        <p className="avviso errore">{motivo}</p>
      </section>
    );
  }

  const partecipanti = 1 + bozza.altri.length;
  const postiLiberi = voce.posti_liberi;
  const posti = riepilogoPosti(partecipanti, postiLiberi);

  const aggiorna = (modifica: (b: Bozza) => Bozza) => setBozza((b) => modifica(structuredClone(b)));

  async function invia(evento: FormEvent) {
    evento.preventDefault();
    setInvio(true);
    setProblemaDiRete(false);
    try {
      const esito = await prenota(data, turno, corpoDellaRichiesta(bozza));
      if (esito.ok) {
        setConfermata(esito.prenotazione);
        window.scrollTo(0, 0);
        return;
      }
      setErrori(esito.rifiuto.errori);
      setPostiLiberiRifiuto(esito.rifiuto.posti_liberi);
      requestAnimationFrame(() => riepilogoErrori.current?.focus());
    } catch {
      setProblemaDiRete(true);
    } finally {
      setInvio(false);
    }
  }

  const campo = (
    nome: string,
    etichetta: string,
    valore: string,
    cambia: (v: string) => void,
    tipo = "text",
    autocomplete?: string,
  ) => {
    const propri = erroriDelCampo(errori, nome);
    const id = `campo-${nome}`;
    return (
      <div className="campo">
        <label htmlFor={id}>{etichetta}</label>
        <input
          id={id}
          type={tipo}
          value={valore}
          autoComplete={autocomplete}
          aria-invalid={propri.length > 0}
          aria-describedby={propri.length > 0 ? `${id}-errore` : undefined}
          onChange={(e) => {
            cambia(e.target.value);
            if (propri.length > 0) setErrori((tutti) => tutti.filter((x) => x.campo !== nome));
          }}
        />
        {propri.length > 0 && (
          <p className="errore-campo" id={`${id}-errore`}>
            {propri.map((e) => messaggioDi(e, postiLiberiRifiuto)).join(" ")}
          </p>
        )}
      </div>
    );
  };

  const erroriGenerali = errori.filter((e) => e.campo === null || e.campo === "partecipanti");

  return (
    <section>
      {tornaAlCalendario}
      <h1>Prenotazione</h1>
      <p className="sottotitolo">
        {descrizione} · <strong>{voce.posti_liberi} posti liberi</strong>
      </p>

      {errori.length > 0 && (
        <div className="avviso errore" ref={riepilogoErrori} tabIndex={-1} role="alert">
          <strong>La Prenotazione non è stata inviata.</strong>
          <ul>
            {errori.map((e) => (
              <li key={`${e.motivo}-${e.campo ?? ""}`}>{messaggioDi(e, postiLiberiRifiuto)}</li>
            ))}
          </ul>
        </div>
      )}
      {problemaDiRete && (
        <p className="avviso errore" role="alert">
          Non riusciamo a raggiungere il maneggio. Controlla la connessione e riprova.
        </p>
      )}

      <form onSubmit={invia} noValidate>
        <fieldset>
          <legend>Ospite (chi prenota, partecipa sempre)</legend>
          <div className="due-colonne">
            {campo(
              "ospite.nome",
              "Nome",
              bozza.ospite.nome,
              (v) => aggiorna((b) => ({ ...b, ospite: { ...b.ospite, nome: v } })),
              "text",
              "given-name",
            )}
            {campo(
              "ospite.cognome",
              "Cognome",
              bozza.ospite.cognome,
              (v) => aggiorna((b) => ({ ...b, ospite: { ...b.ospite, cognome: v } })),
              "text",
              "family-name",
            )}
          </div>
          {campo(
            "ospite.data_nascita",
            "Data di nascita",
            bozza.ospite.data_nascita,
            (v) => aggiorna((b) => ({ ...b, ospite: { ...b.ospite, data_nascita: v } })),
            "date",
            "bday",
          )}
          <AvvisoSottoI10 nascita={bozza.ospite.data_nascita} giorno={data} />
          {campo(
            "ospite.telefono",
            "Telefono",
            bozza.ospite.telefono,
            (v) => aggiorna((b) => ({ ...b, ospite: { ...b.ospite, telefono: v } })),
            "tel",
            "tel",
          )}
          {campo(
            "ospite.email",
            "Email (riceverai qui la conferma e il link personale)",
            bozza.ospite.email,
            (v) => aggiorna((b) => ({ ...b, ospite: { ...b.ospite, email: v } })),
            "email",
            "email",
          )}
        </fieldset>

        {bozza.altri.map((p, i) => (
          <fieldset key={p.chiave}>
            <legend>
              Partecipante {i + 2}{" "}
              <button
                type="button"
                className="link"
                onClick={() =>
                  aggiorna((b) => ({ ...b, altri: b.altri.filter((x) => x.chiave !== p.chiave) }))
                }
              >
                togli
              </button>
            </legend>
            <div className="due-colonne">
              {campo(`partecipanti.${i + 1}.nome`, "Nome", p.nome, (v) =>
                aggiorna((b) => ({
                  ...b,
                  altri: b.altri.map((x) => (x.chiave === p.chiave ? { ...x, nome: v } : x)),
                })),
              )}
              {campo(`partecipanti.${i + 1}.cognome`, "Cognome", p.cognome, (v) =>
                aggiorna((b) => ({
                  ...b,
                  altri: b.altri.map((x) => (x.chiave === p.chiave ? { ...x, cognome: v } : x)),
                })),
              )}
            </div>
            {campo(
              `partecipanti.${i + 1}.data_nascita`,
              "Data di nascita",
              p.data_nascita,
              (v) =>
                aggiorna((b) => ({
                  ...b,
                  altri: b.altri.map((x) =>
                    x.chiave === p.chiave ? { ...x, data_nascita: v } : x,
                  ),
                })),
              "date",
            )}
            <AvvisoSottoI10 nascita={p.data_nascita} giorno={data} />
          </fieldset>
        ))}

        <div className="azioni">
          <button
            type="button"
            className="bottone secondario piccolo"
            disabled={partecipanti >= CAPIENZA}
            onClick={() => {
              const chiave = prossimaChiave.current++;
              aggiorna((b) => ({
                ...b,
                altri: [...b.altri, { chiave, nome: "", cognome: "", data_nascita: "" }],
              }));
            }}
          >
            + Aggiungi Partecipante
          </button>
          <span className={posti.troppi ? "nota errore-testo" : "nota"}>
            {partecipanti} {partecipanti === 1 ? "Partecipante" : "Partecipanti"} · {posti.testo}
          </span>
        </div>
        {erroriGenerali
          .filter((e) => e.campo === "partecipanti")
          .map((e) => (
            <p className="errore-campo" key={e.motivo}>
              {messaggioDi(e, postiLiberiRifiuto)}
            </p>
          ))}

        <label className="spunta">
          <input
            type="checkbox"
            checked={bozza.informativa}
            onChange={(e) => {
              const accettata = e.target.checked;
              aggiorna((b) => ({ ...b, informativa: accettata }));
              setErrori((tutti) => tutti.filter((x) => x.campo !== "informativa_accettata"));
            }}
          />
          <span>
            Ho letto l'informativa sul trattamento dei dati personali, miei e degli altri
            Partecipanti. <span className="nota">(testo provvisorio: lo fornirà il Gestore)</span>
          </span>
        </label>
        {erroriDelCampo(errori, "informativa_accettata").map((e) => (
          <p className="errore-campo" key={e.motivo}>
            {messaggioDi(e)}
          </p>
        ))}
        <p className="nota">Il pagamento si fa al maneggio, alla fine della Passeggiata.</p>
        <div className="azioni">
          <button type="submit" className="bottone" disabled={invio}>
            {invio ? "Invio…" : "Conferma la Prenotazione"}
          </button>
        </div>
      </form>
    </section>
  );
}

function AvvisoSottoI10({ nascita, giorno }: { nascita: string; giorno: string }) {
  if (!sottoI10Anni(nascita, giorno)) return null;
  return (
    <p className="avviso informativo piccolo">
      <span className="etichetta sotto10">sotto i 10 anni</span> Il giorno della Passeggiata avrà{" "}
      {etaAlGiorno(nascita, giorno)} anni. Può partecipare: l'Istruttore decide l'accompagnatore il
      giorno stesso.
    </p>
  );
}

function Conferma({ prenotazione }: { prenotazione: PrenotazioneConfermata }) {
  const { data, turno } = prenotazione.passeggiata;
  const href = hashDi({ pagina: "link", link: prenotazione.link });
  const url = `${window.location.origin}${window.location.pathname}${href}`;
  return (
    <section>
      <p className="avviso successo" role="status">
        <strong>Prenotazione confermata.</strong>{" "}
        {prenotazione.conferma_inviata
          ? `Ti abbiamo inviato la conferma a ${prenotazione.email}.`
          : `Non siamo riusciti a inviare la conferma a ${prenotazione.email}: conserva il link personale qui sotto.`}
      </p>
      <dl className="dettagli">
        <dt>Passeggiata</dt>
        <dd>{descriviPasseggiata(data, turno, fineTurno(turno))}</dd>
        <dt>Partecipanti</dt>
        <dd>
          <ElencoPartecipanti prenotazione={prenotazione} />
        </dd>
        <dt>Contatti</dt>
        <dd>
          {prenotazione.telefono} · {prenotazione.email}
        </dd>
      </dl>
      <p className="titoletto">Il tuo link personale</p>
      <p className="nota">
        Conservalo: serve per vedere la Prenotazione e per la Disdetta. Non serve un account.
      </p>
      <code className="link-personale">{url}</code>
      <div className="azioni">
        <a className="bottone secondario" href={href}>
          Apri il link personale
        </a>
        <a className="bottone secondario" href={hashDi({ pagina: "calendario" })}>
          Torna al calendario
        </a>
      </div>
    </section>
  );
}

export function ElencoPartecipanti({
  prenotazione,
}: {
  prenotazione: {
    passeggiata: { data: string };
    partecipanti: { nome: string; cognome: string; data_nascita: string | null }[];
  };
}) {
  const giorno = prenotazione.passeggiata.data;
  return (
    <ul className="partecipanti">
      {prenotazione.partecipanti.map((p, i) => (
        // biome-ignore lint/suspicious/noArrayIndexKey: elenco in sola lettura, l'ordine è quello della Prenotazione
        <li key={i}>
          {p.nome} {p.cognome}
          {p.data_nascita && <> · {dataBreve(p.data_nascita)}</>}
          {i === 0 && <span className="nota"> (Ospite)</span>}
          {p.data_nascita && sottoI10Anni(p.data_nascita, giorno) && (
            <>
              {" "}
              <span className="etichetta sotto10">sotto i 10 anni</span>
            </>
          )}
        </li>
      ))}
    </ul>
  );
}
