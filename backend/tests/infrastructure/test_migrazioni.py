"""Task 3: la migrazione crea esattamente le tabelle dei modelli ORM."""

from collections.abc import Iterator
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config

from maneggio.infrastructure.config import get_settings

BACKEND = Path(__file__).resolve().parents[2]


@pytest.fixture
def config_alembic(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Config]:
    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{tmp_path / 'migrazioni.db'}")
    get_settings.cache_clear()
    config = Config(str(BACKEND / "alembic.ini"))
    config.set_main_option("script_location", str(BACKEND / "migrations"))
    yield config
    get_settings.cache_clear()


def test_upgrade_allinea_il_database_ai_modelli(config_alembic: Config) -> None:
    command.upgrade(config_alembic, "head")

    command.check(config_alembic)  # solleva un errore se modelli e migrazioni divergono


def test_downgrade_e_di_nuovo_upgrade(config_alembic: Config) -> None:
    command.upgrade(config_alembic, "head")
    command.downgrade(config_alembic, "base")
    command.upgrade(config_alembic, "head")
