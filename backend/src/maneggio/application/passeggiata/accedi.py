"""Accesso del personale: entrata, verifica della sessione, uscita."""

from dataclasses import dataclass
from datetime import timedelta

from maneggio.domain.passeggiata.link_personale import impronta
from maneggio.domain.passeggiata.personale import Account, nuovo_token_sessione
from maneggio.domain.passeggiata.ports import (
    HashPassword,
    Orologio,
    RepositoryAccount,
    RepositorySessioni,
)

DURATA_SESSIONE = timedelta(hours=12)


@dataclass(frozen=True, slots=True)
class SessioneAperta:
    token: str
    account: Account


class Accedi:
    def __init__(
        self,
        orologio: Orologio,
        account: RepositoryAccount,
        sessioni: RepositorySessioni,
        hash_password: HashPassword,
    ) -> None:
        self._orologio = orologio
        self._account = account
        self._sessioni = sessioni
        self._hash = hash_password

    def execute(self, nome_utente: str, password: str) -> SessioneAperta | None:
        credenziali = self._account.trova_credenziali(nome_utente.strip())
        if credenziali is None or not self._hash.verifica(password, credenziali[1]):
            return None
        account = credenziali[0]
        token = nuovo_token_sessione()
        scade_il = self._orologio.adesso() + DURATA_SESSIONE
        self._sessioni.crea(impronta(token), account.id, scade_il)
        return SessioneAperta(token, account)


class VerificaSessione:
    def __init__(self, orologio: Orologio, sessioni: RepositorySessioni) -> None:
        self._orologio = orologio
        self._sessioni = sessioni

    def execute(self, token: str) -> Account | None:
        return self._sessioni.trova_account(impronta(token), self._orologio.adesso())


class Esci:
    def __init__(self, sessioni: RepositorySessioni) -> None:
        self._sessioni = sessioni

    def execute(self, token: str) -> None:
        self._sessioni.elimina(impronta(token))
