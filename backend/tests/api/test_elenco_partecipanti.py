"""Task 9: elenco dei Partecipanti per Gestore e Istruttori (R29, R30)."""

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from maneggio.domain.passeggiata.personale import Ruolo
from tests.api.aiuti import prenota
from tests.api.test_accesso_personale import accedi, crea_account

ELENCO = "/personale/passeggiate/2027-01-09/09:00/partecipanti"


def test_istruttore_vede_i_partecipanti_per_prenotazione_esempio_h1(
    client: TestClient, engine: Engine
) -> None:
    prenota(client, partecipanti=3)
    crea_account(engine, "istruttore", Ruolo.ISTRUTTORE)
    accedi(client, "istruttore")

    risposta = client.get(ELENCO)

    assert risposta.status_code == 200
    dati = risposta.json()
    assert dati["passeggiata"] == {"data": "2027-01-09", "turno": "09:00"}
    assert dati["annullata"] is False
    assert dati["posti_liberi"] == 5
    assert [{k: v for k, v in p.items() if k != "id"} for p in dati["prenotazioni"]] == [
        {
            "telefono": "333 1234567",
            "email": "laura.bianchi@example.com",
            "partecipanti": [
                {"nome": "Laura", "cognome": "Bianchi", "data_nascita": "1985-03-12"},
                {"nome": "Marco", "cognome": "Bianchi", "data_nascita": "1983-07-04"},
                {"nome": "Sofia", "cognome": "Bianchi", "data_nascita": "2017-05-22"},
            ],
        }
    ]


def test_anche_il_gestore_vede_l_elenco(client: TestClient, engine: Engine) -> None:
    crea_account(engine, "gestore", Ruolo.GESTORE)
    accedi(client, "gestore")

    assert client.get(ELENCO).json()["prenotazioni"] == []


def test_senza_account_accesso_negato_esempio_h2(client: TestClient) -> None:
    prenota(client)

    risposta = client.get(ELENCO)

    assert risposta.status_code == 401
    assert "Laura" not in risposta.text


def test_niente_disdette_ne_passeggiate_annullate_esempio_h3(
    client: TestClient, engine: Engine
) -> None:
    disdetta = prenota(client, partecipanti=2, email="paolo@example.com")
    prenota(client, partecipanti=1)
    client.post(f"/prenotazioni/{disdetta['link']}/disdetta")
    prenota(client, "/passeggiate/2027-01-10/11:00/prenotazioni")
    crea_account(engine, "gestore", Ruolo.GESTORE)
    accedi(client, "gestore")
    client.post("/personale/passeggiate/2027-01-10/11:00/annullamento")

    attiva = client.get(ELENCO).json()
    annullata = client.get("/personale/passeggiate/2027-01-10/11:00/partecipanti").json()

    assert [p["email"] for p in attiva["prenotazioni"]] == ["laura.bianchi@example.com"]
    assert annullata["annullata"] is True
    assert annullata["prenotazioni"] == []


def test_turno_inesistente(client: TestClient, engine: Engine) -> None:
    crea_account(engine, "gestore", Ruolo.GESTORE)
    accedi(client, "gestore")

    assert client.get("/personale/passeggiate/2027-01-09/15:00/partecipanti").status_code == 404
