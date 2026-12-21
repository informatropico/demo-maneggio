"""Port del contesto Passeggiata: li implementa l'infrastruttura."""

from datetime import datetime
from typing import Protocol


class Orologio(Protocol):
    """Fornisce l'istante corrente, con fuso orario."""

    def adesso(self) -> datetime: ...
