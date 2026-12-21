"""Task 4: caso d'uso Prenota passeggiata (R14, R15, R17-R19, N5)."""

import pytest
from sqlalchemy import Engine

from maneggio.application.passeggiata.prenota_passeggiata import PrenotaPasseggiata
from maneggio.domain.passeggiata.link_personale import impronta
from maneggio.domain.passeggiata.prenotazione import (
    Motivo,
    PrenotazioneRifiutataError,
    StatoPrenotazione,
)
from maneggio.infrastructure.db.passeggiata_repository import SqlAlchemyRepositoryPrenotazioni
from tests.application.finti import InvioMessaggiFinto, OrologioFisso
from tests.infrastructure.esempi import SABATO_9_ORE_9, richiesta


@pytest.fixture
def repo(engine: Engine) -> SqlAlchemyRepositoryPrenotazioni:
    return SqlAlchemyRepositoryPrenotazioni(engine)


@pytest.fixture
def messaggi() -> InvioMessaggiFinto:
    return InvioMessaggiFinto()


@pytest.fixture
def prenota(
    repo: SqlAlchemyRepositoryPrenotazioni, messaggi: InvioMessaggiFinto
) -> PrenotaPasseggiata:
    return PrenotaPasseggiata(OrologioFisso(), repo, messaggi)


def test_confermata_subito_con_link_e_email_esempi_d1_e1(
    prenota: PrenotaPasseggiata,
    repo: SqlAlchemyRepositoryPrenotazioni,
    messaggi: InvioMessaggiFinto,
) -> None:
    repo.registra(richiesta(partecipanti=3, email="giulia@example.com"), impronta("giulia"))

    esito = prenota.execute(richiesta(partecipanti=3))

    assert esito.prenotazione.stato is StatoPrenotazione.CONFERMATA
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 6
    assert messaggi.conferme == [(esito.prenotazione, esito.link)]
    assert repo.trova_per_link(impronta(esito.link)) == esito.prenotazione


def test_ogni_prenotazione_ha_un_link_diverso_n1(prenota: PrenotaPasseggiata) -> None:
    primo = prenota.execute(richiesta(partecipanti=1)).link
    secondo = prenota.execute(richiesta(partecipanti=1)).link

    assert primo != secondo
    assert len(primo) >= 40


def test_posti_insufficienti_rifiutata_per_intero_esempi_d2_e2_n5(
    prenota: PrenotaPasseggiata,
    repo: SqlAlchemyRepositoryPrenotazioni,
    messaggi: InvioMessaggiFinto,
) -> None:
    repo.registra(richiesta(partecipanti=6), impronta("altri"))

    with pytest.raises(PrenotazioneRifiutataError) as rifiuto:
        prenota.execute(richiesta(partecipanti=4))

    assert [e.motivo for e in rifiuto.value.errori] == [Motivo.POSTI_INSUFFICIENTI]
    assert rifiuto.value.posti_liberi == 2
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 6
    assert messaggi.conferme == []


def test_dati_non_validi_nessun_posto_ne_email_n5(
    prenota: PrenotaPasseggiata,
    repo: SqlAlchemyRepositoryPrenotazioni,
    messaggi: InvioMessaggiFinto,
) -> None:
    with pytest.raises(PrenotazioneRifiutataError) as rifiuto:
        prenota.execute(richiesta(email=""))

    assert [e.motivo for e in rifiuto.value.errori] == [Motivo.DATO_MANCANTE]
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 0
    assert messaggi.conferme == []


def test_passeggiata_annullata_rifiutata_esempio_b1(
    prenota: PrenotaPasseggiata, repo: SqlAlchemyRepositoryPrenotazioni
) -> None:
    repo.annulla(SABATO_9_ORE_9)

    with pytest.raises(PrenotazioneRifiutataError) as rifiuto:
        prenota.execute(richiesta())

    assert [e.motivo for e in rifiuto.value.errori] == [Motivo.PASSEGGIATA_ANNULLATA]


def test_email_non_recapitata_la_prenotazione_resta_confermata_esempio_e3(
    repo: SqlAlchemyRepositoryPrenotazioni,
) -> None:
    guasto = InvioMessaggiFinto(guasto=True)

    esito = PrenotaPasseggiata(OrologioFisso(), repo, guasto).execute(richiesta(partecipanti=2))

    assert esito.prenotazione.stato is StatoPrenotazione.CONFERMATA
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 2


def test_stesso_ospite_due_prenotazioni_indipendenti_esempio_c6(
    prenota: PrenotaPasseggiata, repo: SqlAlchemyRepositoryPrenotazioni
) -> None:
    prima = prenota.execute(richiesta(partecipanti=2))
    seconda = prenota.execute(richiesta(partecipanti=1))

    assert prima.prenotazione.id != seconda.prenotazione.id
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 3
