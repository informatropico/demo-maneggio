"""Adapter SQLAlchemy di RepositoryAccount."""

from sqlalchemy import Engine, select
from sqlalchemy.exc import IntegrityError

from maneggio.domain.passeggiata.personale import Account, Ruolo
from maneggio.domain.passeggiata.ports import NomeUtenteGiaUsatoError
from maneggio.infrastructure.db.engine import build_session_factory
from maneggio.infrastructure.db.models import AccountModel


def account_da_modello(modello: AccountModel) -> Account:
    return Account(modello.id, modello.nome_utente, Ruolo(modello.ruolo))


class SqlAlchemyRepositoryAccount:
    def __init__(self, engine: Engine) -> None:
        self._sessioni = build_session_factory(engine)

    def trova_credenziali(self, nome_utente: str) -> tuple[Account, str] | None:
        with self._sessioni() as sessione:
            modello = sessione.scalars(
                select(AccountModel).where(AccountModel.nome_utente == nome_utente)
            ).one_or_none()
            if modello is None:
                return None
            return account_da_modello(modello), modello.hash_password

    def aggiungi(self, nome_utente: str, ruolo: Ruolo, hash_password: str) -> Account:
        try:
            with self._sessioni.begin() as sessione:
                modello = AccountModel(
                    nome_utente=nome_utente, ruolo=ruolo.value, hash_password=hash_password
                )
                sessione.add(modello)
                sessione.flush()
                return account_da_modello(modello)
        except IntegrityError as errore:
            raise NomeUtenteGiaUsatoError(nome_utente) from errore
