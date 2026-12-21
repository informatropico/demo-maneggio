import type { PartecipanteApi } from "./passeggiate.ts";

export type AccountApi = { nome_utente: string; ruolo: "gestore" | "istruttore" };

export type ElencoApi = {
  passeggiata: { data: string; turno: string };
  annullata: boolean;
  posti_liberi: number;
  prenotazioni: { id: number; telefono: string; email: string; partecipanti: PartecipanteApi[] }[];
};

const percorso = (data: string, turno: string) => `${data}/${encodeURIComponent(turno)}`;

export async function accountCorrente(signal?: AbortSignal): Promise<AccountApi | null> {
  const risposta = await fetch("/api/personale/io", { signal });
  if (risposta.status === 401) return null;
  if (!risposta.ok) throw new Error(`HTTP ${risposta.status}`);
  return (await risposta.json()) as AccountApi;
}

export async function accedi(nomeUtente: string, password: string): Promise<AccountApi | null> {
  const risposta = await fetch("/api/personale/accesso", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ nome_utente: nomeUtente, password }),
  });
  if (risposta.status === 401) return null;
  if (!risposta.ok) throw new Error(`HTTP ${risposta.status}`);
  return (await risposta.json()) as AccountApi;
}

export async function esci(): Promise<void> {
  await fetch("/api/personale/uscita", { method: "POST" });
}

export async function caricaElenco(
  data: string,
  turno: string,
  signal?: AbortSignal,
): Promise<ElencoApi | null> {
  const risposta = await fetch(`/api/personale/passeggiate/${percorso(data, turno)}/partecipanti`, {
    signal,
  });
  if (risposta.status === 401) return null;
  if (!risposta.ok) throw new Error(`HTTP ${risposta.status}`);
  return (await risposta.json()) as ElencoApi;
}

export type ContattoApi = { email: string; telefono: string };

export type EsitoAnnullamento =
  | { ok: true; ospitiAvvisati: number; nonRecapitati: ContattoApi[] }
  | { ok: false; motivo: string };

export async function annulla(data: string, turno: string): Promise<EsitoAnnullamento> {
  const risposta = await fetch(`/api/personale/passeggiate/${percorso(data, turno)}/annullamento`, {
    method: "POST",
  });
  if (risposta.ok) {
    const corpo = (await risposta.json()) as {
      ospiti_avvisati: number;
      avvisi_non_recapitati: ContattoApi[];
    };
    return {
      ok: true,
      ospitiAvvisati: corpo.ospiti_avvisati,
      nonRecapitati: corpo.avvisi_non_recapitati,
    };
  }
  if (risposta.status === 409) {
    return { ok: false, motivo: ((await risposta.json()) as { motivo: string }).motivo };
  }
  return { ok: false, motivo: risposta.status === 403 ? "non_autorizzato" : "errore" };
}
