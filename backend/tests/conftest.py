from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine
from sqlalchemy.pool import StaticPool

from maneggio.api.dependencies import get_engine, get_invio_messaggi, get_orologio
from maneggio.api.main import create_app
from maneggio.infrastructure.db import models  # noqa: F401  (registra le tabelle)
from maneggio.infrastructure.db.engine import Base
from tests.application.finti import InvioMessaggiFinto, OrologioFisso


@pytest.fixture
def engine() -> Iterator[Engine]:
    test_engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(test_engine)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def orologio() -> OrologioFisso:
    return OrologioFisso()


@pytest.fixture
def messaggi() -> InvioMessaggiFinto:
    return InvioMessaggiFinto()


@pytest.fixture
def client(
    engine: Engine, orologio: OrologioFisso, messaggi: InvioMessaggiFinto
) -> Iterator[TestClient]:
    app = create_app()
    app.dependency_overrides[get_engine] = lambda: engine
    app.dependency_overrides[get_orologio] = lambda: orologio
    app.dependency_overrides[get_invio_messaggi] = lambda: messaggi
    with TestClient(app) as test_client:
        yield test_client
