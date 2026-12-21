"""Adapter di InvioMessaggi via SMTP (libreria standard)."""

import smtplib
from dataclasses import dataclass
from email.message import EmailMessage

from maneggio.domain.passeggiata.ports import InvioNonRiuscitoError
from maneggio.domain.passeggiata.prenotazione import Prenotazione
from maneggio.infrastructure.messaggi import testi


@dataclass(frozen=True, slots=True)
class ConfigurazioneSmtp:
    host: str
    porta: int
    mittente: str
    utente: str
    password: str
    starttls: bool
    url_base_link: str


class InvioMessaggiSmtp:
    def __init__(self, configurazione: ConfigurazioneSmtp) -> None:
        self._c = configurazione

    def _invia(self, destinatario: str, oggetto: str, corpo: str) -> None:
        messaggio = EmailMessage()
        messaggio["From"] = self._c.mittente
        messaggio["To"] = destinatario
        messaggio["Subject"] = oggetto
        messaggio.set_content(corpo)
        try:
            with smtplib.SMTP(self._c.host, self._c.porta, timeout=10) as server:
                if self._c.starttls:
                    server.starttls()
                if self._c.utente:
                    server.login(self._c.utente, self._c.password)
                server.send_message(messaggio)
        except (smtplib.SMTPException, OSError) as errore:
            raise InvioNonRiuscitoError(str(errore)) from errore

    def invia_conferma(self, prenotazione: Prenotazione, link: str) -> None:
        oggetto, corpo = testi.conferma(prenotazione, testi.url_link(self._c.url_base_link, link))
        self._invia(prenotazione.email, oggetto, corpo)

    def invia_avviso_annullamento(self, prenotazione: Prenotazione) -> None:
        oggetto, corpo = testi.avviso_annullamento(prenotazione)
        self._invia(prenotazione.email, oggetto, corpo)
