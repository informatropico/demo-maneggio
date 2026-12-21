import type { VoceCalendario } from "../api/passeggiate.ts";

export type Weekend = { sabato: string; passeggiate: VoceCalendario[] };

const GIORNI = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"];
const MESI = [
  "gennaio",
  "febbraio",
  "marzo",
  "aprile",
  "maggio",
  "giugno",
  "luglio",
  "agosto",
  "settembre",
  "ottobre",
  "novembre",
  "dicembre",
];

function daIso(data: string): Date {
  const [anno, mese, giorno] = data.split("-").map(Number);
  return new Date(Date.UTC(anno ?? 0, (mese ?? 1) - 1, giorno ?? 1));
}

function aIso(data: Date): string {
  return data.toISOString().slice(0, 10);
}

export function sabatoDel(data: string): string {
  const giorno = daIso(data);
  if (giorno.getUTCDay() === 0) giorno.setUTCDate(giorno.getUTCDate() - 1);
  return aIso(giorno);
}

export function raggruppaPerWeekend(voci: VoceCalendario[]): Weekend[] {
  const weekend: Weekend[] = [];
  for (const voce of voci) {
    const sabato = sabatoDel(voce.data);
    const ultimo = weekend.at(-1);
    if (ultimo?.sabato === sabato) ultimo.passeggiate.push(voce);
    else weekend.push({ sabato, passeggiate: [voce] });
  }
  return weekend;
}

const ora = (hhmm: string) => hhmm.replace(/^0/, "");

export function descriviGiorno(data: string, conAnno = true): string {
  const giorno = daIso(data);
  const base = `${GIORNI[giorno.getUTCDay()]} ${giorno.getUTCDate()} ${MESI[giorno.getUTCMonth()]}`;
  return conAnno ? `${base} ${giorno.getUTCFullYear()}` : base;
}

export function descriviTurno(inizio: string, fine: string): string {
  return `${ora(inizio)}–${ora(fine)}`;
}

export function descriviPasseggiata(data: string, inizio: string, fine: string): string {
  return `${descriviGiorno(data)}, ${descriviTurno(inizio, fine)}`;
}

export function fineTurno(turno: string): string {
  return turno === "09:00" ? "10:30" : turno === "11:00" ? "12:30" : "";
}

export function dataBreve(data: string): string {
  return data.split("-").reverse().join("/");
}
