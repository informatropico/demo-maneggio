import type { VoceCalendario } from "../api/passeggiate.ts";
import type { AccountApi } from "../api/personale.ts";

export function puoAnnullare(account: AccountApi, voce: VoceCalendario): boolean {
  return account.ruolo === "gestore" && (voce.stato === "prenotabile" || voce.stato === "completa");
}

export function messaggioAnnullamento(ospitiAvvisati: number): string {
  if (ospitiAvvisati === 0) return "Passeggiata annullata. Nessun Ospite da avvisare.";
  if (ospitiAvvisati === 1) return "Passeggiata annullata. 1 Ospite avvisato via email.";
  return `Passeggiata annullata. ${ospitiAvvisati} Ospiti avvisati via email.`;
}
