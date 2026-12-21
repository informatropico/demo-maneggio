import { describe, expect, test } from "bun:test";
import type { VoceCalendario } from "../api/passeggiate.ts";
import { messaggioAnnullamento, puoAnnullare } from "./personale.ts";

const voce = (stato: VoceCalendario["stato"]): VoceCalendario => ({
  data: "2027-01-10",
  turno: "11:00",
  inizio: "11:00",
  fine: "12:30",
  posti_liberi: 8,
  stato,
});

describe("area del personale", () => {
  test("solo il Gestore vede il pulsante di Annullamento", () => {
    expect(puoAnnullare({ nome_utente: "g", ruolo: "gestore" }, voce("prenotabile"))).toBe(true);
    expect(puoAnnullare({ nome_utente: "i", ruolo: "istruttore" }, voce("prenotabile"))).toBe(
      false,
    );
  });

  test("una Passeggiata completa si può annullare, una annullata o iniziata no", () => {
    const gestore = { nome_utente: "g", ruolo: "gestore" } as const;
    expect(puoAnnullare(gestore, voce("completa"))).toBe(true);
    expect(puoAnnullare(gestore, voce("annullata"))).toBe(false);
    expect(puoAnnullare(gestore, voce("iniziata"))).toBe(false);
  });

  test("esito dell'Annullamento", () => {
    expect(messaggioAnnullamento(0, 0)).toBe("Passeggiata annullata. Nessun Ospite da avvisare.");
    expect(messaggioAnnullamento(1, 0)).toBe("Passeggiata annullata. 1 Ospite avvisato via email.");
    expect(messaggioAnnullamento(3, 0)).toBe("Passeggiata annullata. 3 Ospiti avvisati via email.");
  });

  test("gli avvisi non recapitati non si contano come avvisati (G7)", () => {
    expect(messaggioAnnullamento(1, 1)).toBe(
      "Passeggiata annullata. 1 Ospite avvisato via email. 1 avviso non recapitato: contatta l'Ospite qui sotto.",
    );
    expect(messaggioAnnullamento(0, 2)).toBe(
      "Passeggiata annullata. 2 avvisi non recapitati: contatta gli Ospiti qui sotto.",
    );
  });
});
