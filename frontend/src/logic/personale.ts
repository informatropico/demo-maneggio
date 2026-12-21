import type { VoceCalendario } from "../api/passeggiate.ts";
import type { AccountApi } from "../api/personale.ts";

export function puoAnnullare(account: AccountApi, voce: VoceCalendario): boolean {
  return account.ruolo === "gestore" && (voce.stato === "prenotabile" || voce.stato === "completa");
}

export function messaggioAnnullamento(ospitiAvvisati: number, nonRecapitati: number): string {
  const parti = ["Passeggiata annullata."];
  if (ospitiAvvisati === 0 && nonRecapitati === 0) parti.push("Nessun Ospite da avvisare.");
  if (ospitiAvvisati === 1) parti.push("1 Ospite avvisato via email.");
  if (ospitiAvvisati > 1) parti.push(`${ospitiAvvisati} Ospiti avvisati via email.`);
  if (nonRecapitati === 1) parti.push("1 avviso non recapitato: contatta l'Ospite qui sotto.");
  if (nonRecapitati > 1) {
    parti.push(`${nonRecapitati} avvisi non recapitati: contatta gli Ospiti qui sotto.`);
  }
  return parti.join(" ");
}
