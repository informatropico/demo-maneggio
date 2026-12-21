"""Adapter finti per i test dei casi d'uso."""

from dataclasses import dataclass, field
from datetime import datetime

from maneggio.domain.passeggiata.calendario import FUSO_ORARIO
from maneggio.domain.passeggiata.ports import InvioNonRiuscitoError
from maneggio.domain.passeggiata.prenotazione import Prenotazione

LUNEDI_21_DICEMBRE_ORE_10 = datetime(2026, 12, 21, 10, 0, tzinfo=FUSO_ORARIO)


@dataclass
class OrologioFisso:
    istante: datetime = LUNEDI_21_DICEMBRE_ORE_10

    def adesso(self) -> datetime:
        return self.istante


@dataclass
class InvioMessaggiFinto:
    conferme: list[tuple[Prenotazione, str]] = field(default_factory=list)
    avvisi: list[Prenotazione] = field(default_factory=list)
    guasto: bool = False
    indirizzi_guasti: set[str] = field(default_factory=set)

    def _verifica(self, prenotazione: Prenotazione) -> None:
        if self.guasto or prenotazione.email in self.indirizzi_guasti:
            raise InvioNonRiuscitoError("indirizzo inesistente")

    def invia_conferma(self, prenotazione: Prenotazione, link: str) -> None:
        self._verifica(prenotazione)
        self.conferme.append((prenotazione, link))

    def invia_avviso_annullamento(self, prenotazione: Prenotazione) -> None:
        self._verifica(prenotazione)
        self.avvisi.append(prenotazione)
