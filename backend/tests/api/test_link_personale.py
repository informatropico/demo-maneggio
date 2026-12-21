"""Task 6: link personale e Disdetta (R20-R24, N1, N2)."""

from datetime import datetime

from fastapi.testclient import TestClient

from maneggio.domain.passeggiata.calendario import FUSO_ORARIO
from tests.api.aiuti import prenota
from tests.api.test_calendario import voce
from tests.application.finti import OrologioFisso


def test_il_link_mostra_la_propria_prenotazione_r20(client: TestClient) -> None:
    link = prenota(client, partecipanti=3)["link"]

    risposta = client.get(f"/prenotazioni/{link}")

    assert risposta.status_code == 200
    dati = risposta.json()
    assert dati["stato"] == "confermata"
    assert dati["disdetta_possibile"] is True
    assert dati["passeggiata"] == {"data": "2027-01-09", "turno": "09:00"}
    assert [p["nome"] for p in dati["partecipanti"]] == ["Laura", "Marco", "Sofia"]


def test_disdetta_libera_i_posti_esempio_f1(client: TestClient) -> None:
    prenota(client, partecipanti=3, email="giulia@example.com")
    link = prenota(client, partecipanti=3)["link"]
    assert voce(client, "2027-01-09", "09:00")["posti_liberi"] == 2

    risposta = client.post(f"/prenotazioni/{link}/disdetta")

    assert risposta.status_code == 200
    assert risposta.json()["stato"] == "disdetta"
    assert risposta.json()["disdetta_possibile"] is False
    assert voce(client, "2027-01-09", "09:00")["posti_liberi"] == 5


def test_non_si_disdice_due_volte_esempio_f2(client: TestClient) -> None:
    link = prenota(client)["link"]
    client.post(f"/prenotazioni/{link}/disdetta")

    risposta = client.post(f"/prenotazioni/{link}/disdetta")

    assert risposta.status_code == 409
    assert risposta.json() == {"motivo": "gia_disdetta"}
    assert client.get(f"/prenotazioni/{link}").json()["stato"] == "disdetta"


def test_link_inventato_esempio_f3_r24(client: TestClient) -> None:
    assert client.get("/prenotazioni/link-inventato").status_code == 404
    assert client.post("/prenotazioni/link-inventato/disdetta").status_code == 404


def test_un_link_alterato_non_apre_altre_prenotazioni_n1(client: TestClient) -> None:
    link = prenota(client)["link"]
    alterato = link[:-1] + ("A" if link[-1] != "A" else "B")

    assert client.get(f"/prenotazioni/{alterato}").status_code == 404


def test_il_link_non_mostra_le_altre_prenotazioni_n2(client: TestClient) -> None:
    prenota(client, partecipanti=2, email="giulia@example.com")
    link = prenota(client, partecipanti=1)["link"]

    dati = client.get(f"/prenotazioni/{link}").json()

    assert dati["email"] == "laura.bianchi@example.com"
    assert [p["nome"] for p in dati["partecipanti"]] == ["Laura"]


def test_disdetta_rifiutata_dopo_l_inizio_esempio_f4(
    client: TestClient, orologio: OrologioFisso
) -> None:
    link = prenota(client)["link"]
    orologio.istante = datetime(2027, 1, 9, 9, 10, tzinfo=FUSO_ORARIO)

    assert client.get(f"/prenotazioni/{link}").json()["disdetta_possibile"] is False
    risposta = client.post(f"/prenotazioni/{link}/disdetta")

    assert risposta.status_code == 409
    assert risposta.json() == {"motivo": "passeggiata_iniziata"}
    assert client.get(f"/prenotazioni/{link}").json()["stato"] == "confermata"


def test_disdetta_possibile_fino_all_inizio(client: TestClient, orologio: OrologioFisso) -> None:
    link = prenota(client)["link"]
    orologio.istante = datetime(2027, 1, 9, 8, 59, tzinfo=FUSO_ORARIO)

    assert client.post(f"/prenotazioni/{link}/disdetta").status_code == 200
