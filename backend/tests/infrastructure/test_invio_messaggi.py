"""Task 10: adapter di Invio messaggi (R18, R19, R26)."""

import socket
import socketserver
import threading
from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date
from email import message_from_bytes, policy

import pytest

from maneggio.domain.passeggiata.calendario import Passeggiata, Turno
from maneggio.domain.passeggiata.ports import InvioNonRiuscitoError
from maneggio.domain.passeggiata.prenotazione import (
    DatiPartecipante,
    Prenotazione,
    StatoPrenotazione,
)
from maneggio.infrastructure.messaggi.log import InvioMessaggiNelLog
from maneggio.infrastructure.messaggi.smtp import ConfigurazioneSmtp, InvioMessaggiSmtp

PRENOTAZIONE = Prenotazione(
    id=7,
    passeggiata=Passeggiata(date(2027, 1, 9), Turno.NOVE),
    telefono="333 1234567",
    email="laura.bianchi@example.com",
    partecipanti=(
        DatiPartecipante("Laura", "Bianchi", date(1985, 3, 12)),
        DatiPartecipante("Marco", "Bianchi", date(1983, 7, 4)),
        DatiPartecipante("Sofia", "Bianchi", date(2017, 5, 22)),
    ),
    stato=StatoPrenotazione.CONFERMATA,
)


@dataclass
class Casella:
    messaggi: list[bytes] = field(default_factory=list)


class _SmtpMinimo(socketserver.StreamRequestHandler):
    """Server SMTP finto, quanto basta per ricevere un messaggio."""

    casella: Casella

    def _scrivi(self, riga: str) -> None:
        self.wfile.write(f"{riga}\r\n".encode())

    def handle(self) -> None:
        self._scrivi("220 finto")
        while riga := self.rfile.readline():
            comando = riga.decode().strip().upper()
            if comando.startswith(("EHLO", "HELO")):
                self._scrivi("250 finto")
            elif comando == "DATA":
                self._scrivi("354 vai")
                dati = b""
                while (r := self.rfile.readline()) != b".\r\n":
                    dati += r
                self.casella.messaggi.append(dati)
                self._scrivi("250 ok")
            elif comando == "QUIT":
                self._scrivi("221 ciao")
                return
            else:
                self._scrivi("250 ok")


@pytest.fixture
def server_smtp() -> Iterator[tuple[int, Casella]]:
    casella = Casella()
    gestore = type("Gestore", (_SmtpMinimo,), {"casella": casella})
    server = socketserver.ThreadingTCPServer(("127.0.0.1", 0), gestore)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server.server_address[1], casella
    server.shutdown()
    server.server_close()


def configurazione(porta: int) -> ConfigurazioneSmtp:
    return ConfigurazioneSmtp(
        host="127.0.0.1",
        porta=porta,
        mittente="passeggiate@maneggio.example",
        utente="",
        password="",
        starttls=False,
        url_base_link="https://maneggio.example/#",
    )


def test_conferma_via_smtp_con_link_personale_r18(server_smtp: tuple[int, Casella]) -> None:
    porta, casella = server_smtp

    InvioMessaggiSmtp(configurazione(porta)).invia_conferma(PRENOTAZIONE, "abc123")

    email = message_from_bytes(casella.messaggi[0], policy=policy.default)
    assert email["To"] == "laura.bianchi@example.com"
    assert email["From"] == "passeggiate@maneggio.example"
    assert email["Subject"] == "Prenotazione confermata: sabato 9 gennaio 2027, 9:00-10:30"
    corpo = email.get_body().get_content()  # type: ignore[union-attr]
    assert "https://maneggio.example/#/prenotazione/abc123" in corpo
    assert "Laura Bianchi" in corpo and "Marco Bianchi" in corpo and "Sofia Bianchi" in corpo


def test_avviso_di_annullamento_via_smtp_r26(server_smtp: tuple[int, Casella]) -> None:
    porta, casella = server_smtp

    InvioMessaggiSmtp(configurazione(porta)).invia_avviso_annullamento(PRENOTAZIONE)

    email = message_from_bytes(casella.messaggi[0], policy=policy.default)
    assert email["Subject"] == "Passeggiata annullata: sabato 9 gennaio 2027, 9:00-10:30"


def test_server_non_raggiungibile_errore_registrato_r19() -> None:
    with socket.socket() as libero:
        libero.bind(("127.0.0.1", 0))
        porta_chiusa = libero.getsockname()[1]

    with pytest.raises(InvioNonRiuscitoError):
        InvioMessaggiSmtp(configurazione(porta_chiusa)).invia_conferma(PRENOTAZIONE, "abc")


def test_adapter_di_sviluppo_scrive_nel_log(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level("INFO", logger="maneggio.messaggi")

    InvioMessaggiNelLog("http://localhost:5173/#").invia_conferma(PRENOTAZIONE, "abc123")

    assert "http://localhost:5173/#/prenotazione/abc123" in caplog.text
