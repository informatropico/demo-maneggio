"""Composition root: cablaggio tra casi d'uso e adapter di infrastruttura."""

from functools import lru_cache

from sqlalchemy import Engine

from maneggio.application.health.get_health import GetHealth
from maneggio.infrastructure.config import get_settings
from maneggio.infrastructure.db.engine import build_engine
from maneggio.infrastructure.db.health_check import SqlAlchemyHealthCheck


@lru_cache
def get_engine() -> Engine:
    return build_engine(get_settings().database_url)


def get_health_use_case() -> GetHealth:
    return GetHealth(SqlAlchemyHealthCheck(get_engine()))
