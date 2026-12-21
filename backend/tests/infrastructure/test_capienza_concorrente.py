"""Task 3: due Prenotazioni nello stesso istante non superano mai 8 Partecipanti (R16, D3)."""

import threading
from collections.abc import Iterator
from pathlib import Path

import pytest
from sqlalchemy import Engine

from maneggio.domain.passeggiata.link_personale import impronta
from maneggio.domain.passeggiata.prenotazione import Prenotazione
from maneggio.infrastructure.db import models  # noqa: F401
from maneggio.infrastructure.db.engine import Base, build_engine
from maneggio.infrastructure.db.passeggiata_repository import SqlAlchemyRepositoryPrenotazioni
from tests.infrastructure.esempi import SABATO_9_ORE_9, richiesta


@pytest.fixture
def engine_su_file(tmp_path: Path) -> Iterator[Engine]:
    engine = build_engine(f"sqlite:///{tmp_path / 'concorrenza.db'}")
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.mark.parametrize("tentativo", range(10))
def test_ultimi_2_posti_contesi_da_due_ospiti_esempio_d3(
    engine_su_file: Engine, tentativo: int
) -> None:
    repo = SqlAlchemyRepositoryPrenotazioni(engine_su_file)
    assert repo.registra(richiesta(partecipanti=6), impronta(f"base-{tentativo}")) is not None
    partenza = threading.Barrier(2)
    esiti: dict[str, Prenotazione | None] = {}

    def prenota(chi: str, quanti: int) -> None:
        partenza.wait()
        esiti[chi] = repo.registra(richiesta(partecipanti=quanti), impronta(f"{chi}-{tentativo}"))

    ospiti = [
        threading.Thread(target=prenota, args=("due", 2)),
        threading.Thread(target=prenota, args=("uno", 1)),
    ]
    for t in ospiti:
        t.start()
    for t in ospiti:
        t.join()

    # Entrambi gli Ospiti hanno ricevuto una risposta (nessun errore nei thread).
    assert set(esiti) == {"due", "uno"}
    confermate = [chi for chi, esito in esiti.items() if esito is not None]
    occupati = repo.situazione(SABATO_9_ORE_9).posti_occupati
    # Chiunque arrivi primo, l'altro non trova più posto: mai 9 Partecipanti.
    assert len(confermate) == 1
    assert occupati == 6 + {"due": 2, "uno": 1}[confermate[0]]
