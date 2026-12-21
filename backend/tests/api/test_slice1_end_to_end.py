"""Proof della Slice 1: tutti i criteri di successo dell'intento in un solo percorso."""

from fastapi.testclient import TestClient
from sqlalchemy import Engine

from maneggio.domain.passeggiata.personale import Ruolo
from tests.api.aiuti import corpo, prenota
from tests.api.test_accesso_personale import accedi, crea_account
from tests.api.test_calendario import voce
from tests.application.finti import InvioMessaggiFinto

SABATO = "/passeggiate/2027-01-09/09:00"


def test_slice_1_dall_inizio_alla_fine(
    client: TestClient, engine: Engine, messaggi: InvioMessaggiFinto
) -> None:
    crea_account(engine, "gestore", Ruolo.GESTORE)
    crea_account(engine, "istruttore", Ruolo.ISTRUTTORE)

    # PASS-S1.1: l'Ospite vede le Passeggiate dei prossimi weekend con i posti liberi.
    assert voce(client, "2027-01-09", "09:00")["posti_liberi"] == 8

    # PASS-S1.2 e PASS-S1.3: Prenotazione da 3, confermata subito, conferma con link personale.
    laura = prenota(client, f"{SABATO}/prenotazioni", partecipanti=3)
    assert laura["stato"] == "confermata"
    assert messaggi.conferme[-1][1] == laura["link"]
    assert voce(client, "2027-01-09", "09:00")["posti_liberi"] == 5

    # PASS-S1.2: mai più di 8 Partecipanti.
    rifiuto = client.post(f"{SABATO}/prenotazioni", json=corpo(partecipanti=6))
    assert rifiuto.status_code == 422
    assert rifiuto.json()["posti_liberi"] == 5

    # PASS-S1.4: Disdetta dal link personale, i posti tornano liberi.
    assert client.post(f"/prenotazioni/{laura['link']}/disdetta").status_code == 200
    assert voce(client, "2027-01-09", "09:00")["posti_liberi"] == 8

    # Nuova Prenotazione sulla stessa Passeggiata.
    paolo = prenota(client, f"{SABATO}/prenotazioni", partecipanti=2, email="paolo@example.com")

    # PASS-S1.6: l'Istruttore, con il suo account, vede l'elenco dei Partecipanti.
    accedi(client, "istruttore")
    elenco = client.get(f"/personale{SABATO}/partecipanti").json()
    assert [p["email"] for p in elenco["prenotazioni"]] == ["paolo@example.com"]
    assert client.post(f"/personale{SABATO}/annullamento").status_code == 403
    client.post("/personale/uscita")

    # PASS-S1.5: il Gestore annulla, l'Ospite riceve l'avviso.
    accedi(client, "gestore")
    assert client.post(f"/personale{SABATO}/annullamento").json() == {
        "ospiti_avvisati": 1,
        "avvisi_non_recapitati": [],
    }
    assert [p.email for p in messaggi.avvisi] == ["paolo@example.com"]
    assert voce(client, "2027-01-09", "09:00")["stato"] == "annullata"
    assert client.get(f"/prenotazioni/{paolo['link']}").json()["stato"] == "annullata"

    # Senza account l'elenco non è visibile.
    client.post("/personale/uscita")
    assert client.get(f"/personale{SABATO}/partecipanti").status_code == 401
