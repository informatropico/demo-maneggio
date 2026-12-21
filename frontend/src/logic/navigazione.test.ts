import { describe, expect, test } from "bun:test";
import { hashDi, leggiRotta } from "./navigazione.ts";

describe("navigazione con hash", () => {
  test("senza hash si apre il calendario", () => {
    expect(leggiRotta("")).toEqual({ pagina: "calendario" });
    expect(leggiRotta("#/")).toEqual({ pagina: "calendario" });
  });

  test("Prenotazione di una Passeggiata", () => {
    expect(leggiRotta("#/prenota/2027-01-09/09:00")).toEqual({
      pagina: "prenota",
      data: "2027-01-09",
      turno: "09:00",
    });
  });

  test("link personale, come nell'email", () => {
    expect(leggiRotta("#/prenotazione/abc-123_X")).toEqual({ pagina: "link", link: "abc-123_X" });
  });

  test("area del personale", () => {
    expect(leggiRotta("#/personale")).toEqual({ pagina: "personale" });
  });

  test("rotta sconosciuta: calendario", () => {
    expect(leggiRotta("#/boh")).toEqual({ pagina: "calendario" });
  });

  test("andata e ritorno", () => {
    const rotta = { pagina: "prenota", data: "2027-01-09", turno: "11:00" } as const;
    expect(leggiRotta(hashDi(rotta))).toEqual(rotta);
  });
});
