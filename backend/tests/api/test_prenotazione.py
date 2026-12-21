"""Task 5: Prenotazione via API (R5-R15, R17)."""

from fastapi.testclient import TestClient

from tests.api.aiuti import URL_SABATO_9_ORE_9, corpo, prenota
from tests.application.finti import InvioMessaggiFinto


def test_prenotazione_confermata_con_link_personale_esempi_c1_e1(
    client: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    dati = prenota(client, partecipanti=3)

    assert dati["stato"] == "confermata"
    assert dati["passeggiata"] == {"data": "2027-01-09", "turno": "09:00"}
    assert [p["nome"] for p in dati["partecipanti"]] == ["Laura", "Marco", "Sofia"]
    assert dati["telefono"] == "333 1234567"
    assert len(dati["link"]) >= 40
    assert dati["conferma_inviata"] is True
    assert messaggi.conferme[0][1] == dati["link"]


def test_email_non_recapitata_la_conferma_lo_dice_esempio_e3(
    client: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    messaggi.guasto = True

    dati = prenota(client, partecipanti=2)

    assert dati["stato"] == "confermata"
    assert dati["conferma_inviata"] is False


def test_dati_mancanti_con_campi_indicati_esempio_c3(client: TestClient) -> None:
    richiesta = corpo()
    richiesta["ospite"]["email"] = ""
    del richiesta["altri_partecipanti"][0]["data_nascita"]

    risposta = client.post(URL_SABATO_9_ORE_9, json=richiesta)

    assert risposta.status_code == 422
    assert risposta.json() == {
        "errori": [
            {"motivo": "dato_mancante", "campo": "ospite.email"},
            {"motivo": "dato_mancante", "campo": "partecipanti.1.data_nascita"},
        ],
        "posti_liberi": None,
    }


def test_troppi_partecipanti_esempio_c4(client: TestClient) -> None:
    risposta = client.post(URL_SABATO_9_ORE_9, json=corpo(partecipanti=9))

    assert risposta.status_code == 422
    assert risposta.json()["errori"] == [{"motivo": "troppi_partecipanti", "campo": "partecipanti"}]


def test_informativa_non_accettata_esempio_c5(client: TestClient) -> None:
    richiesta = corpo()
    richiesta["informativa_accettata"] = False

    risposta = client.post(URL_SABATO_9_ORE_9, json=richiesta)

    assert risposta.json()["errori"] == [
        {"motivo": "informativa_non_accettata", "campo": "informativa_accettata"}
    ]


def test_posti_insufficienti_esempio_d2(client: TestClient, messaggi: InvioMessaggiFinto) -> None:
    prenota(client, partecipanti=6, email="gallo@example.com")

    risposta = client.post(URL_SABATO_9_ORE_9, json=corpo(partecipanti=4))

    assert risposta.status_code == 422
    assert risposta.json() == {
        "errori": [{"motivo": "posti_insufficienti", "campo": "partecipanti"}],
        "posti_liberi": 2,
    }
    assert len(messaggi.conferme) == 1


def test_oltre_8_settimane_esempio_b4(client: TestClient) -> None:
    risposta = client.post("/passeggiate/2027-02-20/09:00/prenotazioni", json=corpo())

    assert risposta.json()["errori"] == [{"motivo": "fuori_finestra", "campo": None}]


def test_giorno_feriale_non_in_calendario(client: TestClient) -> None:
    risposta = client.post("/passeggiate/2027-01-08/09:00/prenotazioni", json=corpo())

    assert risposta.json()["errori"] == [{"motivo": "non_in_calendario", "campo": None}]


def test_turno_inesistente(client: TestClient) -> None:
    risposta = client.post("/passeggiate/2027-01-09/15:00/prenotazioni", json=corpo())

    assert risposta.status_code == 404
