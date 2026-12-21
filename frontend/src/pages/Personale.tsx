import { type FormEvent, useCallback, useEffect, useState } from "react";
import { fetchHealth } from "../api/health.ts";
import { caricaCalendario, type VoceCalendario } from "../api/passeggiate.ts";
import {
  type AccountApi,
  accedi,
  accountCorrente,
  annulla,
  type ContattoApi,
  caricaElenco,
  type ElencoApi,
  esci,
} from "../api/personale.ts";
import { dataBreve, descriviGiorno, descriviTurno } from "../logic/calendario.ts";
import { CAPIENZA } from "../logic/modulo.ts";
import { messaggioAnnullamento, puoAnnullare } from "../logic/personale.ts";

type Sessione =
  { tipo: "verifica" } | { tipo: "ospite" } | { tipo: "personale"; account: AccountApi };

export function Personale() {
  const [sessione, setSessione] = useState<Sessione>({ tipo: "verifica" });

  useEffect(() => {
    const controller = new AbortController();
    accountCorrente(controller.signal)
      .then((account) => setSessione(account ? { tipo: "personale", account } : { tipo: "ospite" }))
      .catch(() => setSessione({ tipo: "ospite" }));
    return () => controller.abort();
  }, []);

  if (sessione.tipo === "verifica") return <p className="nota">Verifica dell'accesso…</p>;
  if (sessione.tipo === "ospite") {
    return <Accesso onAccesso={(account) => setSessione({ tipo: "personale", account })} />;
  }
  return (
    <AreaPersonale
      account={sessione.account}
      onUscita={async () => {
        await esci();
        setSessione({ tipo: "ospite" });
      }}
    />
  );
}

function Accesso({ onAccesso }: { onAccesso: (account: AccountApi) => void }) {
  const [nomeUtente, setNomeUtente] = useState("");
  const [password, setPassword] = useState("");
  const [errore, setErrore] = useState<string | null>(null);

  async function invia(evento: FormEvent) {
    evento.preventDefault();
    try {
      const account = await accedi(nomeUtente, password);
      if (account) onAccesso(account);
      else setErrore("Nome utente o password non validi.");
    } catch {
      setErrore("Non riusciamo a raggiungere il server. Riprova tra poco.");
    }
  }

  return (
    <section>
      <h1>Area del personale</h1>
      <p className="sottotitolo">Riservata al Gestore e agli Istruttori.</p>
      {errore && (
        <p className="avviso errore" role="alert">
          {errore}
        </p>
      )}
      <form onSubmit={invia}>
        <div className="campo">
          <label htmlFor="nome-utente">Nome utente</label>
          <input
            id="nome-utente"
            value={nomeUtente}
            autoComplete="username"
            onChange={(e) => setNomeUtente(e.target.value)}
          />
        </div>
        <div className="campo">
          <label htmlFor="password">Password</label>
          <input
            id="password"
            type="password"
            value={password}
            autoComplete="current-password"
            onChange={(e) => setPassword(e.target.value)}
          />
        </div>
        <div className="azioni">
          <button type="submit" className="bottone">
            Accedi
          </button>
        </div>
      </form>
    </section>
  );
}

function AreaPersonale({ account, onUscita }: { account: AccountApi; onUscita: () => void }) {
  const [voci, setVoci] = useState<VoceCalendario[]>([]);
  const [scelta, setScelta] = useState<string>("");
  const [elenco, setElenco] = useState<ElencoApi | null>(null);
  const [avviso, setAvviso] = useState<{ tipo: "successo" | "errore"; testo: string } | null>(null);
  const [conferma, setConferma] = useState(false);
  const [daContattare, setDaContattare] = useState<ContattoApi[]>([]);
  const [statoSistema, setStatoSistema] = useState("verifica…");

  const ricaricaCalendario = useCallback(async () => {
    const nuove = await caricaCalendario();
    setVoci(nuove);
    setScelta((attuale) => attuale || (nuove[0] ? `${nuove[0].data}|${nuove[0].turno}` : ""));
  }, []);

  useEffect(() => {
    ricaricaCalendario().catch(() =>
      setAvviso({ tipo: "errore", testo: "Calendario non disponibile." }),
    );
    fetchHealth()
      .then((h) => setStatoSistema(h.database === "ok" ? "connesso" : "database non raggiungibile"))
      .catch(() => setStatoSistema("non raggiungibile"));
  }, [ricaricaCalendario]);

  const [data = "", turno = ""] = scelta.split("|");
  const voce = voci.find((v) => v.data === data && v.turno === turno);

  useEffect(() => {
    if (!data || !turno) return;
    const controller = new AbortController();
    setElenco(null);
    caricaElenco(data, turno, controller.signal)
      .then((e) => {
        if (e === null) onUscita();
        else setElenco(e);
      })
      .catch(() => undefined);
    return () => controller.abort();
  }, [data, turno, onUscita]);

  async function confermaAnnullamento() {
    setConferma(false);
    const esito = await annulla(data, turno);
    if (esito.ok) {
      setAvviso({
        tipo: esito.nonRecapitati.length > 0 ? "errore" : "successo",
        testo: messaggioAnnullamento(esito.ospitiAvvisati, esito.nonRecapitati.length),
      });
      setDaContattare(esito.nonRecapitati);
    } else {
      const testi: Record<string, string> = {
        gia_annullata: "La Passeggiata è già annullata.",
        passeggiata_iniziata: "La Passeggiata è già iniziata: non si può annullare.",
        non_autorizzato: "Solo il Gestore annulla una Passeggiata.",
      };
      setAvviso({ tipo: "errore", testo: testi[esito.motivo] ?? "Annullamento non riuscito." });
    }
    await ricaricaCalendario();
    setElenco(await caricaElenco(data, turno));
  }

  const totale = elenco?.prenotazioni.reduce((n, p) => n + p.partecipanti.length, 0) ?? 0;

  return (
    <section>
      <div className="azioni" style={{ justifyContent: "space-between", marginTop: 0 }}>
        <h1>Area del personale</h1>
        <button type="button" className="bottone secondario piccolo" onClick={onUscita}>
          Esci
        </button>
      </div>
      <p className="sottotitolo">
        {account.nome_utente} · {account.ruolo === "gestore" ? "Gestore" : "Istruttore"}
      </p>

      <div className="campo">
        <label htmlFor="passeggiata">Passeggiata</label>
        <select
          id="passeggiata"
          value={scelta}
          onChange={(e) => {
            setScelta(e.target.value);
            setAvviso(null);
            setConferma(false);
            setDaContattare([]);
          }}
        >
          {voci.map((v) => (
            <option key={`${v.data}|${v.turno}`} value={`${v.data}|${v.turno}`}>
              {descriviGiorno(v.data, false)}, {descriviTurno(v.inizio, v.fine)}
              {v.stato === "annullata"
                ? " (annullata)"
                : ` · ${CAPIENZA - v.posti_liberi} ${CAPIENZA - v.posti_liberi === 1 ? "Partecipante" : "Partecipanti"}`}
            </option>
          ))}
        </select>
      </div>

      {avviso && (
        <p className={`avviso ${avviso.tipo}`} role="status">
          {avviso.testo}
        </p>
      )}

      {daContattare.length > 0 && (
        <ul className="partecipanti">
          {daContattare.map((c) => (
            <li key={c.email + c.telefono}>
              <a href={`tel:${c.telefono}`}>{c.telefono}</a> ·{" "}
              <a href={`mailto:${c.email}`}>{c.email}</a>
            </li>
          ))}
        </ul>
      )}

      {elenco?.annullata && <p className="avviso errore">Questa Passeggiata è annullata.</p>}

      {elenco && !elenco.annullata && (
        <>
          <h2 className="titoletto">
            Partecipanti: {totale} su {CAPIENZA} · {elenco.posti_liberi} posti liberi
          </h2>
          {elenco.prenotazioni.length === 0 ? (
            <p className="nota">Nessuna Prenotazione.</p>
          ) : (
            <table>
              <thead>
                <tr>
                  <th>Ospite e contatti</th>
                  <th>Partecipanti</th>
                </tr>
              </thead>
              <tbody>
                {elenco.prenotazioni.map((p) => (
                  <tr key={p.id}>
                    <td>
                      <strong>
                        {p.partecipanti[0]?.nome} {p.partecipanti[0]?.cognome}
                      </strong>
                      <br />
                      <a href={`tel:${p.telefono}`}>{p.telefono}</a>
                      <br />
                      <a href={`mailto:${p.email}`}>{p.email}</a>
                    </td>
                    <td>
                      {p.partecipanti.map((x, posizione) => (
                        // biome-ignore lint/suspicious/noArrayIndexKey: elenco in sola lettura, l'ordine è quello della Prenotazione
                        <div key={posizione}>
                          {x.nome} {x.cognome}
                          {x.data_nascita && (
                            <span className="nota"> · {dataBreve(x.data_nascita)}</span>
                          )}
                        </div>
                      ))}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          )}
        </>
      )}

      {voce && puoAnnullare(account, voce) && !conferma && (
        <div className="azioni">
          <button type="button" className="bottone pericolo" onClick={() => setConferma(true)}>
            Annulla questa Passeggiata
          </button>
        </div>
      )}
      {conferma && (
        <div className="avviso informativo">
          <p>
            L'Annullamento è definitivo: tutte le Prenotazioni vengono annullate e ogni Ospite
            riceve un avviso via email.
          </p>
          <div className="azioni">
            <button type="button" className="bottone pericolo" onClick={confermaAnnullamento}>
              Sì, annulla la Passeggiata
            </button>
            <button type="button" className="bottone secondario" onClick={() => setConferma(false)}>
              No
            </button>
          </div>
        </div>
      )}
      <p className="nota">Stato del sistema: {statoSistema}</p>
    </section>
  );
}
