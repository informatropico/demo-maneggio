from datetime import datetime

from maneggio.domain.passeggiata.calendario import FUSO_ORARIO


class OrologioDiSistema:
    """Adapter di Orologio: l'istante corrente nell'ora italiana."""

    def adesso(self) -> datetime:
        return datetime.now(FUSO_ORARIO)
