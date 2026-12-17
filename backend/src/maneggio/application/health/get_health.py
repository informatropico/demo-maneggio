from maneggio.domain.health import HealthCheckPort, HealthStatus


class GetHealth:
    """Query: restituisce lo stato di salute del sistema."""

    def __init__(self, health_check: HealthCheckPort) -> None:
        self._health_check = health_check

    def execute(self) -> HealthStatus:
        return HealthStatus(database_ok=self._health_check.database_is_reachable())
