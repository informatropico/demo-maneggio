"""Adapter di InvioMessaggi per lo sviluppo: scrive i messaggi nel log invece di inviarli."""

import logging

from maneggio.domain.passeggiata.prenotazione import Prenotazione

logger = logging.getLogger("maneggio.messaggi")


class InvioMessaggiNelLog:
    def __init__(self, url_base_link: str) -> None:
        self._url_base_link = url_base_link.rstrip("/")

    def invia_conferma(self, prenotazione: Prenotazione, link: str) -> None:
        logger.info(
            "Conferma a %s: Prenotazione %s, link personale %s/prenotazione/%s",
            prenotazione.email,
            prenotazione.id,
            self._url_base_link,
            link,
        )

    def invia_avviso_annullamento(self, prenotazione: Prenotazione) -> None:
        logger.info(
            "Avviso di Annullamento a %s: Prenotazione %s", prenotazione.email, prenotazione.id
        )
