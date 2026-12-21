import { describe, expect, test } from "bun:test";
import type { VoceCalendario } from "../api/passeggiate.ts";
import { descriviPasseggiata, motivoNonPrenotabile, raggruppaPerWeekend } from "./calendario.ts";

const voce = (data: string, turno: string): VoceCalendario => ({
  data,
  turno,
  inizio: turno,
  fine: turno === "09:00" ? "10:30" : "12:30",
  posti_liberi: 8,
  stato: "prenotabile",
});

describe("calendario", () => {
  test("le Passeggiate si raggruppano per weekend", () => {
    const weekend = raggruppaPerWeekend([
      voce("2026-12-26", "09:00"),
      voce("2026-12-26", "11:00"),
      voce("2026-12-27", "09:00"),
      voce("2027-01-02", "09:00"),
    ]);
    expect(weekend.map((w) => [w.sabato, w.passeggiate.length])).toEqual([
      ["2026-12-26", 3],
      ["2027-01-02", 1],
    ]);
  });

  test("un calendario che inizia di domenica parte dal sabato prima", () => {
    const weekend = raggruppaPerWeekend([voce("2027-01-03", "09:00")]);
    expect(weekend[0]?.sabato).toBe("2027-01-02");
  });

  test("descrizione in italiano", () => {
    expect(descriviPasseggiata("2027-01-09", "09:00", "10:30")).toBe(
      "sabato 9 gennaio 2027, 9:00–10:30",
    );
  });

  test("una Passeggiata non prenotabile spiega perché (A5, B1, B2, B4)", () => {
    const con = (stato: VoceCalendario["stato"]) => ({ ...voce("2027-01-09", "09:00"), stato });
    expect(motivoNonPrenotabile(con("prenotabile"))).toBeNull();
    expect(motivoNonPrenotabile(con("annullata"))).toBe(
      "Questa Passeggiata è stata annullata dal Gestore: scegline un'altra.",
    );
    expect(motivoNonPrenotabile(con("completa"))).toBe(
      "Questa Passeggiata è completa: non ci sono posti liberi.",
    );
    expect(motivoNonPrenotabile(con("iniziata"))).toBe(
      "Questa Passeggiata è già iniziata: non si può più prenotare.",
    );
    expect(motivoNonPrenotabile(undefined)).toBe(
      "Questa Passeggiata non è nel calendario: si prenota il sabato e la domenica, fino a 8 settimane in anticipo.",
    );
  });
});
