"""Task 8: Annullamento di una Passeggiata (R4, R11, R25-R28, F5)."""

from datetime import datetime

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine

from maneggio.domain.passeggiata.calendario import FUSO_ORARIO
from maneggio.domain.passeggiata.personale import Ruolo
from tests.api.aiuti import corpo, prenota
from tests.api.test_accesso_personale import accedi, crea_account
from tests.api.test_calendario import voce
from tests.application.finti import InvioMessaggiFinto, OrologioFisso

DOMENICA_10_ORE_11 = "/passeggiate/2027-01-10/11:00"
ANNULLA = f"/personale{DOMENICA_10_ORE_11}/annullamento"


@pytest.fixture
def come_gestore(client: TestClient, engine: Engine) -> TestClient:
    crea_account(engine, "gestore", Ruolo.GESTORE)
    accedi(client, "gestore")
    return client


def test_gestore_annulla_e_avvisa_gli_ospiti_esempio_g1(
    come_gestore: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    client = come_gestore
    prenota(client, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=2)
    prenota(client, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=1, email="paolo@example.com")

    risposta = client.post(ANNULLA)

    assert risposta.status_code == 200
    assert risposta.json() == {"ospiti_avvisati": 2, "avvisi_non_recapitati": []}
    assert sorted(p.email for p in messaggi.avvisi) == [
        "laura.bianchi@example.com",
        "paolo@example.com",
    ]
    assert voce(client, "2027-01-10", "11:00")["stato"] == "annullata"
    assert voce(client, "2027-01-10", "11:00")["posti_liberi"] == 0


def test_annullata_non_e_piu_prenotabile_esempi_a5_b1(come_gestore: TestClient) -> None:
    come_gestore.post(ANNULLA)

    risposta = come_gestore.post(f"{DOMENICA_10_ORE_11}/prenotazioni", json=corpo())

    assert risposta.status_code == 422
    assert risposta.json()["errori"] == [{"motivo": "passeggiata_annullata", "campo": None}]


def test_senza_prenotazioni_nessuna_email_esempio_g2(
    come_gestore: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    assert come_gestore.post(ANNULLA).json() == {"ospiti_avvisati": 0, "avvisi_non_recapitati": []}
    assert messaggi.avvisi == []


def test_istruttore_non_puo_annullare_esempio_g3_r27(client: TestClient, engine: Engine) -> None:
    crea_account(engine, "istruttore", Ruolo.ISTRUTTORE)
    accedi(client, "istruttore")

    assert client.post(ANNULLA).status_code == 403
    assert voce(client, "2027-01-10", "11:00")["stato"] == "prenotabile"


def test_senza_account_non_si_annulla_r27(client: TestClient) -> None:
    assert client.post(ANNULLA).status_code == 401


def test_dopo_l_inizio_non_si_annulla_esempio_g4(
    come_gestore: TestClient, orologio: OrologioFisso
) -> None:
    orologio.istante = datetime(2027, 1, 10, 11, 30, tzinfo=FUSO_ORARIO)
    accedi(come_gestore, "gestore")  # la sessione di 20 giorni prima è scaduta

    risposta = come_gestore.post(ANNULLA)

    assert risposta.status_code == 409
    assert risposta.json() == {"motivo": "passeggiata_iniziata"}


def test_avviso_solo_alle_prenotazioni_confermate_esempio_g5(
    come_gestore: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    client = come_gestore
    prenota(client, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=1)
    paolo = prenota(
        client, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=1, email="paolo@example.com"
    )
    client.post(f"/prenotazioni/{paolo['link']}/disdetta")

    assert client.post(ANNULLA).json() == {"ospiti_avvisati": 1, "avvisi_non_recapitati": []}
    assert [p.email for p in messaggi.avvisi] == ["laura.bianchi@example.com"]


def test_annullamento_definitivo_esempio_g6(come_gestore: TestClient) -> None:
    come_gestore.post(ANNULLA)

    risposta = come_gestore.post(ANNULLA)

    assert risposta.status_code == 409
    assert risposta.json() == {"motivo": "gia_annullata"}


def test_giorno_non_in_calendario(come_gestore: TestClient) -> None:
    risposta = come_gestore.post("/personale/passeggiate/2027-01-08/11:00/annullamento")

    assert risposta.status_code == 409
    assert risposta.json() == {"motivo": "non_in_calendario"}


def test_il_link_mostra_la_prenotazione_annullata_esempio_f5(come_gestore: TestClient) -> None:
    link = prenota(come_gestore, f"{DOMENICA_10_ORE_11}/prenotazioni")["link"]
    come_gestore.post(ANNULLA)

    dettaglio = come_gestore.get(f"/prenotazioni/{link}").json()
    disdetta = come_gestore.post(f"/prenotazioni/{link}/disdetta")

    assert dettaglio["stato"] == "annullata"
    assert dettaglio["disdetta_possibile"] is False
    assert disdetta.status_code == 409
    assert disdetta.json() == {"motivo": "passeggiata_annullata"}


def test_un_avviso_non_recapitato_non_blocca_gli_altri(
    come_gestore: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    prenota(come_gestore, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=1)
    messaggi.guasto = True

    risposta = come_gestore.post(ANNULLA)

    assert risposta.status_code == 200
    assert voce(come_gestore, "2027-01-10", "11:00")["stato"] == "annullata"


def test_il_gestore_sa_quali_avvisi_non_sono_stati_recapitati_esempio_g7(
    come_gestore: TestClient, messaggi: InvioMessaggiFinto
) -> None:
    client = come_gestore
    prenota(client, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=2)
    prenota(client, f"{DOMENICA_10_ORE_11}/prenotazioni", partecipanti=1, email="paolo@example.com")
    messaggi.indirizzi_guasti = {"paolo@example.com"}

    risposta = client.post(ANNULLA)

    assert risposta.json() == {
        "ospiti_avvisati": 1,
        "avvisi_non_recapitati": [{"email": "paolo@example.com", "telefono": "333 1234567"}],
    }
