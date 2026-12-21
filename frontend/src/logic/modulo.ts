import type { CorpoPrenotazione, ErroreApi } from "../api/passeggiate.ts";

export type DatiPersona = { nome: string; cognome: string; data_nascita: string };
export type AltroPartecipante = DatiPersona & { chiave: number };
export type Bozza = {
  ospite: DatiPersona & { telefono: string; email: string };
  altri: AltroPartecipante[];
  informativa: boolean;
};

export const CAPIENZA = 8;

export function bozzaVuota(): Bozza {
  return {
    ospite: { nome: "", cognome: "", data_nascita: "", telefono: "", email: "" },
    altri: [],
    informativa: false,
  };
}

export function corpoDellaRichiesta(bozza: Bozza): CorpoPrenotazione {
  return {
    ospite: { ...bozza.ospite, data_nascita: bozza.ospite.data_nascita || null },
    altri_partecipanti: bozza.altri.map(({ nome, cognome, data_nascita }) => ({
      nome,
      cognome,
      data_nascita: data_nascita || null,
    })),
    informativa_accettata: bozza.informativa,
  };
}

export function etaAlGiorno(nascita: string, giorno: string): number {
  const [an, mn, gn] = nascita.split("-").map(Number);
  const [ag, mg, gg] = giorno.split("-").map(Number);
  const anni = (ag ?? 0) - (an ?? 0);
  const primaDelCompleanno = (mg ?? 0) < (mn ?? 0) || (mg === mn && (gg ?? 0) < (gn ?? 0));
  return primaDelCompleanno ? anni - 1 : anni;
}

/** Solo informativo nella Slice 1: l'Istruttore decide l'accompagnatore il giorno stesso. */
export function sottoI10Anni(nascita: string, giorno: string): boolean {
  return nascita !== "" && etaAlGiorno(nascita, giorno) < 10;
}

const NOMI_CAMPI: Record<string, string> = {
  nome: "il nome",
  cognome: "il cognome",
  data_nascita: "la data di nascita",
  telefono: "il telefono",
  email: "l'email",
};

function diChi(campo: string): string {
  if (campo.startsWith("ospite.")) return "dell'Ospite";
  const indice = Number(campo.split(".")[1]);
  return `del Partecipante ${indice + 1}`;
}

export function messaggioDi(errore: ErroreApi, postiLiberi?: number | null): string {
  const campo = errore.campo ?? "";
  const nomeCampo = NOMI_CAMPI[campo.split(".").at(-1) ?? ""] ?? "un dato";
  switch (errore.motivo) {
    case "dato_mancante":
      return `Manca ${nomeCampo} ${diChi(campo)}.`;
    case "email_non_valida":
      return "L'email non sembra valida.";
    case "data_nascita_futura":
      return `La data di nascita ${diChi(campo)} è nel futuro.`;
    case "troppi_partecipanti":
      return `Una Prenotazione ha al massimo ${CAPIENZA} Partecipanti.`;
    case "informativa_non_accettata":
      return "Per prenotare devi accettare l'informativa sui dati personali.";
    case "posti_insufficienti":
      return `I posti non bastano: ne restano ${postiLiberi ?? 0}. Nessun posto è stato occupato.`;
    case "passeggiata_annullata":
      return "La Passeggiata è stata annullata dal Gestore: scegline un'altra.";
    case "passeggiata_iniziata":
      return "La Passeggiata è già iniziata: non si può più prenotare.";
    case "fuori_finestra":
      return "Si prenota al massimo 8 settimane in anticipo.";
    case "non_in_calendario":
      return "Le Passeggiate si svolgono solo il sabato e la domenica.";
    default:
      return "La Prenotazione non è valida.";
  }
}

export function erroriDelCampo(errori: ErroreApi[], campo: string): ErroreApi[] {
  return errori.filter((e) => e.campo === campo);
}

export function riepilogoPosti(
  partecipanti: number,
  postiLiberi: number,
): { testo: string; troppi: boolean } {
  if (partecipanti > postiLiberi) {
    return { testo: `Più dei posti liberi (${postiLiberi}).`, troppi: true };
  }
  const restano = postiLiberi - partecipanti;
  return {
    testo: `Rest${restano === 1 ? "a 1 posto" : `ano ${restano} posti`} dopo questa Prenotazione.`,
    troppi: false,
  };
}
