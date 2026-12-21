export type StatoNelCalendario = "prenotabile" | "completa" | "annullata" | "iniziata";

export type VoceCalendario = {
  data: string;
  turno: string;
  inizio: string;
  fine: string;
  posti_liberi: number;
  stato: StatoNelCalendario;
};

export type ErroreApi = { motivo: string; campo: string | null };
export type Rifiuto = { errori: ErroreApi[]; posti_liberi: number | null };

export type PartecipanteApi = { nome: string; cognome: string; data_nascita: string | null };

export type CorpoPrenotazione = {
  ospite: PartecipanteApi & { telefono: string; email: string };
  altri_partecipanti: PartecipanteApi[];
  informativa_accettata: boolean;
};

export type StatoPrenotazione = "confermata" | "disdetta" | "annullata";

export type PrenotazioneApi = {
  id: number;
  passeggiata: { data: string; turno: string };
  stato: StatoPrenotazione;
  telefono: string;
  email: string;
  partecipanti: PartecipanteApi[];
};

export type PrenotazioneConfermata = PrenotazioneApi & { link: string; conferma_inviata: boolean };
export type DettaglioPrenotazione = PrenotazioneApi & { disdetta_possibile: boolean };

export class ErroreHttp extends Error {
  constructor(
    readonly status: number,
    readonly corpo: unknown,
  ) {
    super(`HTTP ${status}`);
  }
}

async function json<T>(risposta: Response): Promise<T> {
  const corpo: unknown = await risposta.json().catch(() => null);
  if (!risposta.ok) throw new ErroreHttp(risposta.status, corpo);
  return corpo as T;
}

const percorso = (data: string, turno: string) => `${data}/${encodeURIComponent(turno)}`;

export async function caricaCalendario(signal?: AbortSignal): Promise<VoceCalendario[]> {
  const dati = await json<{ passeggiate: VoceCalendario[] }>(
    await fetch("/api/passeggiate", { signal }),
  );
  return dati.passeggiate;
}

export type EsitoPrenotazione =
  { ok: true; prenotazione: PrenotazioneConfermata } | { ok: false; rifiuto: Rifiuto };

export async function prenota(
  data: string,
  turno: string,
  corpo: CorpoPrenotazione,
): Promise<EsitoPrenotazione> {
  const risposta = await fetch(`/api/passeggiate/${percorso(data, turno)}/prenotazioni`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(corpo),
  });
  if (risposta.status === 422) {
    return { ok: false, rifiuto: (await risposta.json()) as Rifiuto };
  }
  return { ok: true, prenotazione: await json<PrenotazioneConfermata>(risposta) };
}

export async function caricaPrenotazione(
  link: string,
  signal?: AbortSignal,
): Promise<DettaglioPrenotazione | null> {
  const risposta = await fetch(`/api/prenotazioni/${encodeURIComponent(link)}`, { signal });
  if (risposta.status === 404) return null;
  return json<DettaglioPrenotazione>(risposta);
}

export type EsitoDisdetta =
  { ok: true; prenotazione: DettaglioPrenotazione } | { ok: false; motivo: string };

export async function disdici(link: string): Promise<EsitoDisdetta> {
  const risposta = await fetch(`/api/prenotazioni/${encodeURIComponent(link)}/disdetta`, {
    method: "POST",
  });
  if (risposta.status === 409 || risposta.status === 404) {
    const corpo = (await risposta.json()) as { motivo?: string };
    return { ok: false, motivo: corpo.motivo ?? "link_non_valido" };
  }
  return { ok: true, prenotazione: await json<DettaglioPrenotazione>(risposta) };
}
