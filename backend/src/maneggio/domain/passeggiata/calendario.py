"""Calendario delle Passeggiate: Turni, finestra di prenotazione, ora italiana."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo

FUSO_ORARIO = ZoneInfo("Europe/Rome")
CAPIENZA = 8
FINESTRA_GIORNI = 56

_SABATO = 5
_DOMENICA = 6


class Turno(StrEnum):
    """Fascia oraria fissa di una Passeggiata."""

    NOVE = "09:00"
    UNDICI = "11:00"

    @property
    def inizio(self) -> time:
        return time.fromisoformat(self.value)

    @property
    def fine(self) -> time:
        return (datetime.combine(date.min, self.inizio) + timedelta(minutes=90)).time()

    @property
    def etichetta(self) -> str:
        return f"{self.inizio.hour}:{self.inizio:%M}-{self.fine.hour}:{self.fine:%M}"


@dataclass(frozen=True, slots=True, order=True)
class Passeggiata:
    """Uscita a cavallo in una data e in un Turno precisi."""

    data: date
    turno: Turno

    @property
    def inizio(self) -> datetime:
        return datetime.combine(self.data, self.turno.inizio, tzinfo=FUSO_ORARIO)

    def e_in_calendario(self) -> bool:
        return self.data.weekday() in (_SABATO, _DOMENICA)

    def e_nella_finestra(self, oggi: date) -> bool:
        return oggi <= self.data <= oggi + timedelta(days=FINESTRA_GIORNI)

    def e_iniziata(self, adesso: datetime) -> bool:
        return adesso >= self.inizio


def oggi_in_italia(adesso: datetime) -> date:
    return adesso.astimezone(FUSO_ORARIO).date()


def calendario(oggi: date) -> list[Passeggiata]:
    """Le Passeggiate di ogni sabato e domenica da oggi a oggi + 56 giorni, estremi inclusi."""
    giorni = (oggi + timedelta(days=n) for n in range(FINESTRA_GIORNI + 1))
    return [
        Passeggiata(giorno, turno)
        for giorno in giorni
        if giorno.weekday() in (_SABATO, _DOMENICA)
        for turno in Turno
    ]
