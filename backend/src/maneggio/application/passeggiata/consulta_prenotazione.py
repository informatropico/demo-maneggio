"""Query: la Prenotazione aperta dal link personale."""

from dataclasses import dataclass
from datetime import datetime

from maneggio.domain.passeggiata.link_personale import impronta
from maneggio.domain.passeggiata.ports import Orologio, RepositoryPrenotazioni
from maneggio.domain.passeggiata.prenotazione import Prenotazione, StatoPrenotazione


@dataclass(frozen=True, slots=True)
class DettaglioPrenotazione:
    prenotazione: Prenotazione
    disdetta_possibile: bool


def disdetta_possibile(prenotazione: Prenotazione, adesso: datetime) -> bool:
    return prenotazione.stato is StatoPrenotazione.CONFERMATA and not (
        prenotazione.passeggiata.e_iniziata(adesso)
    )


class ConsultaPrenotazione:
    def __init__(self, orologio: Orologio, repository: RepositoryPrenotazioni) -> None:
        self._orologio = orologio
        self._repository = repository

    def execute(self, link: str) -> DettaglioPrenotazione | None:
        prenotazione = self._repository.trova_per_link(impronta(link))
        if prenotazione is None:
            return None
        return DettaglioPrenotazione(
            prenotazione, disdetta_possibile(prenotazione, self._orologio.adesso())
        )
