"""Task 10: in sviluppo le email simulate devono comparire davvero nel log del server."""

import logging

from maneggio.api.main import create_app


def test_il_log_dei_messaggi_e_visibile_a_livello_info() -> None:
    create_app()
    logger = logging.getLogger("maneggio.messaggi")

    assert logger.isEnabledFor(logging.INFO)
    assert logging.getLogger("maneggio").handlers
