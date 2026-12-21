"""Task 5: calendario delle Passeggiate (R2, R3, R4)."""

from typing import Any

from fastapi.testclient import TestClient

from tests.api.aiuti import prenota


def voce(client: TestClient, data: str, turno: str) -> dict[str, Any]:
    passeggiate = client.get("/passeggiate").json()["passeggiate"]
    trovate = [p for p in passeggiate if p["data"] == data and p["turno"] == turno]
    assert len(trovate) == 1
    risultato: dict[str, Any] = trovate[0]
    return risultato


def test_calendario_degli_8_weekend_esempi_a1_a3(client: TestClient) -> None:
    passeggiate = client.get("/passeggiate").json()["passeggiate"]

    assert len(passeggiate) == 32
    assert passeggiate[0] == {
        "data": "2026-12-26",
        "turno": "09:00",
        "inizio": "09:00",
        "fine": "10:30",
        "posti_liberi": 8,
        "stato": "prenotabile",
    }
    assert passeggiate[-1]["data"] == "2027-02-14"
    assert voce(client, "2027-01-09", "11:00")["posti_liberi"] == 8


def test_posti_liberi_esempio_a2(client: TestClient) -> None:
    url = "/passeggiate/2027-01-10/09:00/prenotazioni"
    prenota(client, url, partecipanti=3)
    prenota(client, url, partecipanti=2, email="paolo@example.com")

    assert voce(client, "2027-01-10", "09:00")["posti_liberi"] == 3


def test_passeggiata_completa(client: TestClient) -> None:
    prenota(client, partecipanti=8)

    assert voce(client, "2027-01-09", "09:00") | {} == {
        "data": "2027-01-09",
        "turno": "09:00",
        "inizio": "09:00",
        "fine": "10:30",
        "posti_liberi": 0,
        "stato": "completa",
    }
