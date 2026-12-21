"""Comandi da terminale per predisporre gli account del personale.

Uso, dalla root del repository:
    uv --directory backend run python -m maneggio.infrastructure.cli \
        crea-account <nome> --ruolo gestore
"""

import argparse
import getpass
import sys
from collections.abc import Callable, Sequence

from sqlalchemy import Engine

from maneggio.domain.passeggiata.personale import Ruolo
from maneggio.domain.passeggiata.ports import NomeUtenteGiaUsatoError
from maneggio.infrastructure.accesso.account import SqlAlchemyRepositoryAccount
from maneggio.infrastructure.accesso.password import ScryptHashPassword
from maneggio.infrastructure.config import get_settings
from maneggio.infrastructure.db.engine import build_engine

LUNGHEZZA_MINIMA_PASSWORD = 10


def _chiedi_password() -> str:
    password = getpass.getpass("Password: ")
    if password != getpass.getpass("Ripeti la password: "):
        print("Le due password non coincidono.", file=sys.stderr)
        return ""
    return password


def main(
    argomenti: Sequence[str] | None = None,
    *,
    engine: Engine | None = None,
    chiedi_password: Callable[[], str] = _chiedi_password,
) -> int:
    parser = argparse.ArgumentParser(prog="maneggio")
    comandi = parser.add_subparsers(dest="comando", required=True)
    crea = comandi.add_parser("crea-account", help="Crea l'account di un Gestore o Istruttore")
    crea.add_argument("nome_utente")
    crea.add_argument("--ruolo", choices=[r.value for r in Ruolo], required=True)
    opzioni = parser.parse_args(argomenti)

    password = chiedi_password()
    if len(password) < LUNGHEZZA_MINIMA_PASSWORD:
        print(
            f"La password deve avere almeno {LUNGHEZZA_MINIMA_PASSWORD} caratteri.", file=sys.stderr
        )
        return 1
    repository = SqlAlchemyRepositoryAccount(engine or build_engine(get_settings().database_url))
    try:
        account = repository.aggiungi(
            opzioni.nome_utente, Ruolo(opzioni.ruolo), ScryptHashPassword().calcola(password)
        )
    except NomeUtenteGiaUsatoError:
        print(f"L'account '{opzioni.nome_utente}' esiste già.", file=sys.stderr)
        return 1
    print(f"Account creato: {account.nome_utente} ({account.ruolo.value}).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
