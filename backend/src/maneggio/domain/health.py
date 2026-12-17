"""Port e value object per la verifica di salute del sistema."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True, slots=True)
class HealthStatus:
    database_ok: bool

    @property
    def is_healthy(self) -> bool:
        return self.database_ok


class HealthCheckPort(Protocol):
    """Verifica che la persistenza sia raggiungibile."""

    def database_is_reachable(self) -> bool: ...
