"""Adapter di InvioMessaggi per lo sviluppo: scrive i messaggi nel log invece di inviarli."""

import logging

from maneggio.domain.passeggiata.prenotazione import Prenotazione
from maneggio.infrastructure.messaggi import testi

logger = logging.getLogger("maneggio.messaggi")


class InvioMessaggiNelLog:
    def __init__(self, url_base_link: str) -> None:
        self._url_base_link = url_base_link

    def invia_conferma(self, prenotazione: Prenotazione, link: str) -> None:
        oggetto, corpo = testi.conferma(prenotazione, testi.url_link(self._url_base_link, link))
        logger.info("Email a %s · %s\n%s", prenotazione.email, oggetto, corpo)

    def invia_avviso_annullamento(self, prenotazione: Prenotazione) -> None:
        oggetto, corpo = testi.avviso_annullamento(prenotazione)
        logger.info("Email a %s · %s\n%s", prenotazione.email, oggetto, corpo)
