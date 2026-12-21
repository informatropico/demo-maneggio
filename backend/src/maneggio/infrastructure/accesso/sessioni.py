"""Adapter SQLAlchemy di RepositorySessioni. Gli istanti si salvano in UTC."""

from datetime import UTC, datetime

from sqlalchemy import Engine, delete

from maneggio.domain.passeggiata.personale import Account
from maneggio.infrastructure.accesso.account import account_da_modello
from maneggio.infrastructure.db.engine import build_session_factory
from maneggio.infrastructure.db.models import AccountModel, SessioneModel


def _in_utc(istante: datetime) -> datetime:
    # SQLite non conserva il fuso: un valore senza fuso è sempre UTC.
    if istante.tzinfo is None:
        return istante.replace(tzinfo=UTC)
    return istante.astimezone(UTC)


class SqlAlchemyRepositorySessioni:
    def __init__(self, engine: Engine) -> None:
        self._sessioni = build_session_factory(engine)

    def crea(self, impronta_token: str, account_id: int, scade_il: datetime) -> None:
        with self._sessioni.begin() as sessione:
            sessione.add(
                SessioneModel(
                    impronta=impronta_token, account_id=account_id, scade_il=_in_utc(scade_il)
                )
            )

    def trova_account(self, impronta_token: str, adesso: datetime) -> Account | None:
        with self._sessioni() as sessione:
            modello = sessione.get(SessioneModel, impronta_token)
            if modello is None or _in_utc(modello.scade_il) <= _in_utc(adesso):
                return None
            return account_da_modello(sessione.get_one(AccountModel, modello.account_id))

    def elimina(self, impronta_token: str) -> None:
        with self._sessioni.begin() as sessione:
            sessione.execute(delete(SessioneModel).where(SessioneModel.impronta == impronta_token))
