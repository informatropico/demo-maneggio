import { describe, expect, test } from "bun:test";
import {
  bozzaVuota,
  corpoDellaRichiesta,
  erroriDelCampo,
  etaAlGiorno,
  messaggioDi,
  riepilogoPosti,
  sottoI10Anni,
} from "./modulo.ts";

describe("modulo di Prenotazione", () => {
  test("l'Ospite è il primo Partecipante, gli altri seguono", () => {
    const bozza = bozzaVuota();
    bozza.ospite = {
      nome: "Laura",
      cognome: "Bianchi",
      data_nascita: "1985-03-12",
      telefono: "333 1234567",
      email: "laura.bianchi@example.com",
    };
    bozza.altri.push({ chiave: 1, nome: "Sofia", cognome: "Bianchi", data_nascita: "2017-05-22" });
    bozza.informativa = true;

    expect(corpoDellaRichiesta(bozza)).toEqual({
      ospite: bozza.ospite,
      altri_partecipanti: [{ nome: "Sofia", cognome: "Bianchi", data_nascita: "2017-05-22" }],
      informativa_accettata: true,
    });
  });

  test("una data di nascita vuota non viene inviata", () => {
    const bozza = bozzaVuota();
    bozza.altri.push({ chiave: 1, nome: "Sofia", cognome: "", data_nascita: "" });
    expect(corpoDellaRichiesta(bozza).altri_partecipanti[0]?.data_nascita).toBeNull();
  });

  test("età il giorno della Passeggiata e avviso sotto i 10 anni", () => {
    expect(etaAlGiorno("2017-05-22", "2027-01-09")).toBe(9);
    expect(etaAlGiorno("2017-01-09", "2027-01-09")).toBe(10);
    expect(sottoI10Anni("2017-05-22", "2027-01-09")).toBe(true);
    expect(sottoI10Anni("2017-01-09", "2027-01-09")).toBe(false);
    expect(sottoI10Anni("", "2027-01-09")).toBe(false);
  });

  test("messaggi degli errori nel linguaggio del glossario", () => {
    expect(messaggioDi({ motivo: "dato_mancante", campo: "ospite.email" })).toBe(
      "Manca l'email dell'Ospite.",
    );
    expect(messaggioDi({ motivo: "dato_mancante", campo: "partecipanti.2.cognome" })).toBe(
      "Manca il cognome del Partecipante 3.",
    );
    expect(messaggioDi({ motivo: "posti_insufficienti", campo: "partecipanti" }, 2)).toBe(
      "I posti non bastano: ne restano 2. Nessun posto è stato occupato.",
    );
    expect(messaggioDi({ motivo: "passeggiata_annullata", campo: null })).toBe(
      "La Passeggiata è stata annullata dal Gestore: scegline un'altra.",
    );
  });

  test("errori di un campo", () => {
    const errori = [
      { motivo: "dato_mancante", campo: "ospite.email" },
      { motivo: "informativa_non_accettata", campo: "informativa_accettata" },
    ];
    expect(erroriDelCampo(errori, "ospite.email")).toHaveLength(1);
    expect(erroriDelCampo(errori, "ospite.nome")).toHaveLength(0);
  });

  test("riepilogo dei posti", () => {
    expect(riepilogoPosti(3, 5)).toEqual({
      testo: "Restano 2 posti dopo questa Prenotazione.",
      troppi: false,
    });
    expect(riepilogoPosti(4, 2)).toEqual({ testo: "Più dei posti liberi (2).", troppi: true });
  });
});
