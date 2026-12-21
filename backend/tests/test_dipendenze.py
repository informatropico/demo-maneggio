"""Task 10: l'adapter di Invio messaggi si sceglie da configurazione."""

import pytest

from maneggio.api.dependencies import get_invio_messaggi
from maneggio.infrastructure.config import get_settings
from maneggio.infrastructure.messaggi.log import InvioMessaggiNelLog
from maneggio.infrastructure.messaggi.smtp import InvioMessaggiSmtp


@pytest.mark.parametrize(
    ("valore", "atteso"), [("log", InvioMessaggiNelLog), ("smtp", InvioMessaggiSmtp)]
)
def test_scelta_dell_adapter(
    monkeypatch: pytest.MonkeyPatch, valore: str, atteso: type[object]
) -> None:
    monkeypatch.setenv("INVIO_MESSAGGI", valore)
    get_settings.cache_clear()
    try:
        assert isinstance(get_invio_messaggi(), atteso)
    finally:
        get_settings.cache_clear()
