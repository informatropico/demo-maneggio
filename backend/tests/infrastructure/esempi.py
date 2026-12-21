"""Dati d'esempio della spec, condivisi dai test."""

from datetime import date

from maneggio.domain.passeggiata.calendario import Passeggiata, Turno
from maneggio.domain.passeggiata.prenotazione import (
    DatiOspite,
    DatiPartecipante,
    RichiestaPrenotazione,
)

SABATO_9_ORE_9 = Passeggiata(date(2027, 1, 9), Turno.NOVE)
DOMENICA_10_ORE_11 = Passeggiata(date(2027, 1, 10), Turno.UNDICI)


def ospite(nome: str = "Laura", email: str = "laura.bianchi@example.com") -> DatiOspite:
    return DatiOspite(nome, "Bianchi", date(1985, 3, 12), "333 1234567", email)


def richiesta(
    passeggiata: Passeggiata = SABATO_9_ORE_9,
    partecipanti: int = 3,
    nome: str = "Laura",
    email: str = "laura.bianchi@example.com",
) -> RichiestaPrenotazione:
    altri = tuple(
        DatiPartecipante(f"Partecipante{i}", "Bianchi", date(2017, 5, 22))
        for i in range(1, partecipanti)
    )
    return RichiestaPrenotazione(passeggiata, ospite(nome, email), altri, True)
