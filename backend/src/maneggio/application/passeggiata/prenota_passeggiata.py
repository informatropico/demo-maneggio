"""Comando: Prenota passeggiata."""

import logging
from dataclasses import dataclass

from maneggio.domain.passeggiata.calendario import CAPIENZA
from maneggio.domain.passeggiata.link_personale import impronta, nuovo_link
from maneggio.domain.passeggiata.ports import (
    InvioMessaggi,
    InvioNonRiuscitoError,
    Orologio,
    RepositoryPrenotazioni,
)
from maneggio.domain.passeggiata.prenotazione import (
    Errore,
    Motivo,
    Prenotazione,
    PrenotazioneRifiutataError,
    RichiestaPrenotazione,
    valida_richiesta,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class PrenotazioneConfermata:
    prenotazione: Prenotazione
    link: str
    conferma_inviata: bool


class PrenotaPasseggiata:
    def __init__(
        self, orologio: Orologio, repository: RepositoryPrenotazioni, messaggi: InvioMessaggi
    ) -> None:
        self._orologio = orologio
        self._repository = repository
        self._messaggi = messaggi

    def _rifiuta_per_posti(self, richiesta: RichiestaPrenotazione) -> PrenotazioneRifiutataError:
        situazione = self._repository.situazione(richiesta.passeggiata)
        if situazione.annullata:
            return PrenotazioneRifiutataError([Errore(Motivo.PASSEGGIATA_ANNULLATA)])
        return PrenotazioneRifiutataError(
            [Errore(Motivo.POSTI_INSUFFICIENTI, "partecipanti")],
            posti_liberi=CAPIENZA - situazione.posti_occupati,
        )

    def execute(self, richiesta: RichiestaPrenotazione) -> PrenotazioneConfermata:
        situazione = self._repository.situazione(richiesta.passeggiata)
        errori = valida_richiesta(
            richiesta, adesso=self._orologio.adesso(), annullata=situazione.annullata
        )
        if errori:
            raise PrenotazioneRifiutataError(errori)

        link = nuovo_link()
        prenotazione = self._repository.registra(richiesta, impronta(link))
        if prenotazione is None:
            raise self._rifiuta_per_posti(richiesta)

        try:
            self._messaggi.invia_conferma(prenotazione, link)
        except InvioNonRiuscitoError:
            # R19: la Prenotazione resta confermata, l'Ospite ha già visto il link a schermo.
            logger.warning("Conferma non recapitata per la Prenotazione %s", prenotazione.id)
            return PrenotazioneConfermata(prenotazione, link, conferma_inviata=False)
        return PrenotazioneConfermata(prenotazione, link, conferma_inviata=True)
