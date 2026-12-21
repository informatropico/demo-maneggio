"""Task 7: accesso del personale (R27, R29, R30)."""

from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from maneggio.domain.passeggiata.personale import Ruolo
from maneggio.infrastructure.accesso.account import SqlAlchemyRepositoryAccount
from maneggio.infrastructure.accesso.password import ScryptHashPassword
from tests.application.finti import OrologioFisso


def crea_account(engine: Engine, nome: str, ruolo: Ruolo, password: str = "segreta-123") -> None:
    SqlAlchemyRepositoryAccount(engine).aggiungi(
        nome, ruolo, ScryptHashPassword().calcola(password)
    )


@pytest.fixture
def gestore(engine: Engine) -> str:
    crea_account(engine, "gestore", Ruolo.GESTORE)
    return "gestore"


def accedi(client: TestClient, nome: str, password: str = "segreta-123") -> int:
    return client.post(
        "/personale/accesso", json={"nome_utente": nome, "password": password}
    ).status_code


def test_accesso_con_password_giusta(client: TestClient, gestore: str) -> None:
    risposta = client.post(
        "/personale/accesso", json={"nome_utente": gestore, "password": "segreta-123"}
    )

    assert risposta.status_code == 200
    assert risposta.json() == {"nome_utente": "gestore", "ruolo": "gestore"}
    cookie = risposta.headers["set-cookie"]
    assert cookie.startswith("sessione=")
    assert "HttpOnly" in cookie
    assert "samesite=lax" in cookie.lower()
    assert client.get("/personale/io").json() == {"nome_utente": "gestore", "ruolo": "gestore"}


def test_password_sbagliata_rifiutata(client: TestClient, gestore: str) -> None:
    assert accedi(client, gestore, "sbagliata") == 401
    assert accedi(client, "sconosciuto") == 401
    assert client.get("/personale/io").status_code == 401


def test_senza_accesso_niente_area_personale_r30(client: TestClient) -> None:
    assert client.get("/personale/io").status_code == 401
    client.cookies.set("sessione", "inventata")
    assert client.get("/personale/io").status_code == 401


def test_uscita_invalida_la_sessione(client: TestClient, gestore: str) -> None:
    accedi(client, gestore)
    vecchio = client.cookies.get("sessione")
    assert vecchio is not None

    assert client.post("/personale/uscita").status_code == 204

    client.cookies.set("sessione", vecchio)
    assert client.get("/personale/io").status_code == 401


def test_la_sessione_scade(client: TestClient, gestore: str, orologio: OrologioFisso) -> None:
    accedi(client, gestore)
    partenza: datetime = orologio.istante

    orologio.istante = partenza + timedelta(hours=11, minutes=59)
    assert client.get("/personale/io").status_code == 200
    orologio.istante = partenza + timedelta(hours=12)
    assert client.get("/personale/io").status_code == 401


def test_istruttore_ha_il_suo_ruolo(client: TestClient, engine: Engine) -> None:
    crea_account(engine, "istruttore", Ruolo.ISTRUTTORE)

    accedi(client, "istruttore")

    assert client.get("/personale/io").json()["ruolo"] == "istruttore"
