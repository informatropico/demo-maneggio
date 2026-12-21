"""Comando: Disdici prenotazione, dal link personale."""

from enum import StrEnum

from maneggio.application.passeggiata.consulta_prenotazione import DettaglioPrenotazione
from maneggio.domain.passeggiata.link_personale import impronta
from maneggio.domain.passeggiata.ports import Orologio, RepositoryPrenotazioni
from maneggio.domain.passeggiata.prenotazione import StatoPrenotazione


class MotivoDisdettaRifiutata(StrEnum):
    LINK_NON_VALIDO = "link_non_valido"
    GIA_DISDETTA = "gia_disdetta"
    PASSEGGIATA_ANNULLATA = "passeggiata_annullata"
    PASSEGGIATA_INIZIATA = "passeggiata_iniziata"


class DisdettaRifiutataError(Exception):
    def __init__(self, motivo: MotivoDisdettaRifiutata) -> None:
        super().__init__(motivo.value)
        self.motivo = motivo


class DisdiciPrenotazione:
    def __init__(self, orologio: Orologio, repository: RepositoryPrenotazioni) -> None:
        self._orologio = orologio
        self._repository = repository

    def execute(self, link: str) -> DettaglioPrenotazione:
        prenotazione = self._repository.trova_per_link(impronta(link))
        if prenotazione is None:
            raise DisdettaRifiutataError(MotivoDisdettaRifiutata.LINK_NON_VALIDO)
        if prenotazione.stato is StatoPrenotazione.DISDETTA:
            raise DisdettaRifiutataError(MotivoDisdettaRifiutata.GIA_DISDETTA)
        if prenotazione.stato is StatoPrenotazione.ANNULLATA:
            raise DisdettaRifiutataError(MotivoDisdettaRifiutata.PASSEGGIATA_ANNULLATA)
        if prenotazione.passeggiata.e_iniziata(self._orologio.adesso()):
            raise DisdettaRifiutataError(MotivoDisdettaRifiutata.PASSEGGIATA_INIZIATA)
        if not self._repository.disdici(prenotazione.id):
            # Stato cambiato nel frattempo (Disdetta doppia o Annullamento): rileggo il motivo.
            return self.execute(link)
        disdetta = self._repository.trova_per_link(impronta(link))
        assert disdetta is not None
        return DettaglioPrenotazione(disdetta, disdetta_possibile=False)
