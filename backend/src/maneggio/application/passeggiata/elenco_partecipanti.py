"""Query: elenco dei Partecipanti di una Passeggiata, per il personale."""

from dataclasses import dataclass

from maneggio.domain.passeggiata.calendario import CAPIENZA, Passeggiata
from maneggio.domain.passeggiata.personale import Account
from maneggio.domain.passeggiata.ports import RepositoryPrenotazioni
from maneggio.domain.passeggiata.prenotazione import Prenotazione


@dataclass(frozen=True, slots=True)
class ElencoDellaPasseggiata:
    passeggiata: Passeggiata
    annullata: bool
    posti_liberi: int
    prenotazioni: list[Prenotazione]


class ElencoPartecipanti:
    def __init__(self, repository: RepositoryPrenotazioni) -> None:
        self._repository = repository

    def execute(self, account: Account, passeggiata: Passeggiata) -> ElencoDellaPasseggiata:
        """Riservato al personale: l'account è richiesto, qualunque sia il ruolo (R29)."""
        del account
        situazione = self._repository.situazione(passeggiata)
        return ElencoDellaPasseggiata(
            passeggiata=passeggiata,
            annullata=situazione.annullata,
            posti_liberi=0 if situazione.annullata else CAPIENZA - situazione.posti_occupati,
            prenotazioni=self._repository.prenotazioni_confermate(passeggiata),
        )
