"""Richieste HTTP d'esempio per i test delle API."""

from typing import Any

from fastapi.testclient import TestClient

URL_SABATO_9_ORE_9 = "/passeggiate/2027-01-09/09:00/prenotazioni"


def corpo(partecipanti: int = 3, email: str = "laura.bianchi@example.com") -> dict[str, Any]:
    altri = [
        {"nome": "Marco", "cognome": "Bianchi", "data_nascita": "1983-07-04"},
        {"nome": "Sofia", "cognome": "Bianchi", "data_nascita": "2017-05-22"},
        *[
            {"nome": f"Amico{i}", "cognome": "Rossi", "data_nascita": "1990-01-01"}
            for i in range(max(0, partecipanti - 3))
        ],
    ][: partecipanti - 1]
    return {
        "ospite": {
            "nome": "Laura",
            "cognome": "Bianchi",
            "data_nascita": "1985-03-12",
            "telefono": "333 1234567",
            "email": email,
        },
        "altri_partecipanti": altri,
        "informativa_accettata": True,
    }


def prenota(client: TestClient, url: str = URL_SABATO_9_ORE_9, **kwargs: Any) -> dict[str, Any]:
    risposta = client.post(url, json=corpo(**kwargs))
    assert risposta.status_code == 201, risposta.text
    dati: dict[str, Any] = risposta.json()
    return dati
