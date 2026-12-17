from fastapi.testclient import TestClient

from maneggio.api.dependencies import get_health_use_case
from maneggio.api.main import create_app
from maneggio.application.health.get_health import GetHealth


def test_health_returns_ok_when_database_is_reachable(client: TestClient) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "ok"}


class _UnreachableDatabase:
    def database_is_reachable(self) -> bool:
        return False


def test_health_returns_503_when_database_is_unreachable() -> None:
    app = create_app()
    app.dependency_overrides[get_health_use_case] = lambda: GetHealth(_UnreachableDatabase())

    with TestClient(app) as client:
        response = client.get("/health")

    assert response.status_code == 503
    assert response.json() == {"status": "error", "database": "error"}
