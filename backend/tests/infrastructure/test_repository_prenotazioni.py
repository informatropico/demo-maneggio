"""Task 3: persistenza delle Prenotazioni (R14, R15, R21, R25)."""

from datetime import date

from sqlalchemy import Engine

from maneggio.domain.passeggiata.calendario import Passeggiata, Turno
from maneggio.domain.passeggiata.link_personale import impronta, nuovo_link
from maneggio.domain.passeggiata.ports import SituazionePasseggiata
from maneggio.domain.passeggiata.prenotazione import StatoPrenotazione
from maneggio.infrastructure.db.passeggiata_repository import SqlAlchemyRepositoryPrenotazioni
from tests.infrastructure.esempi import DOMENICA_10_ORE_11, SABATO_9_ORE_9, richiesta


def test_una_passeggiata_senza_prenotazioni_e_libera(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)

    assert repo.situazione(SABATO_9_ORE_9) == SituazionePasseggiata(0, False)
    assert repo.situazioni(date(2027, 1, 1), date(2027, 1, 31)) == {}


def test_registra_occupa_i_posti_e_salva_i_partecipanti_esempio_d1(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)

    prenotazione = repo.registra(richiesta(partecipanti=3), impronta("link-laura"))

    assert prenotazione is not None
    assert prenotazione.stato is StatoPrenotazione.CONFERMATA
    assert prenotazione.partecipanti[0].nome == "Laura"
    assert len(prenotazione.partecipanti) == 3
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 3
    assert repo.trova_per_link(impronta("link-laura")) == prenotazione


def test_posti_insufficienti_nessun_posto_occupato_esempio_d2(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)
    repo.registra(richiesta(partecipanti=6), impronta("a"))

    assert repo.registra(richiesta(partecipanti=4), impronta("b")) is None
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 6
    assert repo.trova_per_link(impronta("b")) is None


def test_fino_a_8_partecipanti_esempio_d4(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)

    assert repo.registra(richiesta(partecipanti=8), impronta("a")) is not None
    assert repo.registra(richiesta(partecipanti=1), impronta("b")) is None


def test_link_sconosciuto_esempio_f3(engine: Engine) -> None:
    assert SqlAlchemyRepositoryPrenotazioni(engine).trova_per_link(impronta(nuovo_link())) is None


def test_disdetta_libera_i_posti_una_volta_sola_esempi_f1_f2(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)
    repo.registra(richiesta(partecipanti=3), impronta("altra"))
    prenotazione = repo.registra(richiesta(partecipanti=3), impronta("laura"))
    assert prenotazione is not None

    assert repo.disdici(prenotazione.id) is True
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 3
    assert repo.disdici(prenotazione.id) is False
    assert repo.situazione(SABATO_9_ORE_9).posti_occupati == 3
    trovata = repo.trova_per_link(impronta("laura"))
    assert trovata is not None
    assert trovata.stato is StatoPrenotazione.DISDETTA


def test_annullamento_riguarda_solo_le_prenotazioni_confermate_esempio_g5(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)
    laura = repo.registra(richiesta(DOMENICA_10_ORE_11, 2), impronta("laura"))
    paolo = repo.registra(richiesta(DOMENICA_10_ORE_11, 1, "Paolo", "paolo@example.com"), "p")
    assert laura is not None and paolo is not None
    repo.disdici(paolo.id)

    annullate = repo.annulla(DOMENICA_10_ORE_11)

    assert annullate is not None
    assert [p.email for p in annullate] == ["laura.bianchi@example.com"]
    assert repo.situazione(DOMENICA_10_ORE_11) == SituazionePasseggiata(0, True)
    trovata = repo.trova_per_link(impronta("laura"))
    assert trovata is not None and trovata.stato is StatoPrenotazione.ANNULLATA


def test_annullamento_senza_prenotazioni_e_definitivo_esempi_g2_g6(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)

    assert repo.annulla(SABATO_9_ORE_9) == []
    assert repo.annulla(SABATO_9_ORE_9) is None
    assert repo.registra(richiesta(partecipanti=1), impronta("x")) is None


def test_situazioni_e_prenotazioni_confermate(engine: Engine) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine)
    repo.registra(richiesta(SABATO_9_ORE_9, 3), impronta("a"))
    repo.registra(richiesta(SABATO_9_ORE_9, 2, "Paolo", "paolo@example.com"), impronta("b"))
    repo.annulla(DOMENICA_10_ORE_11)

    assert repo.situazioni(date(2027, 1, 1), date(2027, 1, 31)) == {
        SABATO_9_ORE_9: SituazionePasseggiata(5, False),
        DOMENICA_10_ORE_11: SituazionePasseggiata(0, True),
    }
    assert [p.email for p in repo.prenotazioni_confermate(SABATO_9_ORE_9)] == [
        "laura.bianchi@example.com",
        "paolo@example.com",
    ]
    assert repo.prenotazioni_confermate(Passeggiata(date(2027, 1, 16), Turno.NOVE)) == []
