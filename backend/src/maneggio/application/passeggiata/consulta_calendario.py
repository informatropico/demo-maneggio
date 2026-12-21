"""Query: calendario delle Passeggiate con i posti liberi."""

from dataclasses import dataclass
from enum import StrEnum

from maneggio.domain.passeggiata.calendario import (
    CAPIENZA,
    Passeggiata,
    calendario,
    oggi_in_italia,
)
from maneggio.domain.passeggiata.ports import (
    Orologio,
    RepositoryPrenotazioni,
    SituazionePasseggiata,
)


class StatoNelCalendario(StrEnum):
    PRENOTABILE = "prenotabile"
    COMPLETA = "completa"
    ANNULLATA = "annullata"
    INIZIATA = "iniziata"


@dataclass(frozen=True, slots=True)
class VoceCalendario:
    passeggiata: Passeggiata
    posti_liberi: int
    stato: StatoNelCalendario


class ConsultaCalendario:
    def __init__(self, orologio: Orologio, repository: RepositoryPrenotazioni) -> None:
        self._orologio = orologio
        self._repository = repository

    def execute(self) -> list[VoceCalendario]:
        adesso = self._orologio.adesso()
        passeggiate = calendario(oggi_in_italia(adesso))
        situazioni = self._repository.situazioni(passeggiate[0].data, passeggiate[-1].data)
        voci = []
        for passeggiata in passeggiate:
            situazione = situazioni.get(passeggiata, SituazionePasseggiata())
            liberi = 0 if situazione.annullata else CAPIENZA - situazione.posti_occupati
            if situazione.annullata:
                stato = StatoNelCalendario.ANNULLATA
            elif passeggiata.e_iniziata(adesso):
                stato = StatoNelCalendario.INIZIATA
            elif liberi <= 0:
                stato = StatoNelCalendario.COMPLETA
            else:
                stato = StatoNelCalendario.PRENOTABILE
            voci.append(VoceCalendario(passeggiata, liberi, stato))
        return voci
