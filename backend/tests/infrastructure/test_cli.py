"""Task 7: gli account del personale si creano da terminale."""

import pytest
from sqlalchemy import Engine

from maneggio.domain.passeggiata.personale import Ruolo
from maneggio.infrastructure.accesso.account import SqlAlchemyRepositoryAccount
from maneggio.infrastructure.accesso.password import ScryptHashPassword
from maneggio.infrastructure.cli import main


def test_crea_account_del_gestore(engine: Engine) -> None:
    codice = main(
        ["crea-account", "mario", "--ruolo", "gestore"],
        engine=engine,
        chiedi_password=lambda: "segreta-123",
    )

    assert codice == 0
    trovato = SqlAlchemyRepositoryAccount(engine).trova_credenziali("mario")
    assert trovato is not None
    account, hash_password = trovato
    assert account.ruolo is Ruolo.GESTORE
    assert ScryptHashPassword().verifica("segreta-123", hash_password)
    assert "segreta-123" not in hash_password


def test_nome_utente_gia_usato(engine: Engine, capsys: pytest.CaptureFixture[str]) -> None:
    argomenti = ["crea-account", "mario", "--ruolo", "istruttore"]
    main(argomenti, engine=engine, chiedi_password=lambda: "segreta-123")

    assert main(argomenti, engine=engine, chiedi_password=lambda: "altra-password-123") == 1
    assert "esiste già" in capsys.readouterr().err


def test_password_troppo_corta(engine: Engine) -> None:
    assert (
        main(
            ["crea-account", "mario", "--ruolo", "gestore"],
            engine=engine,
            chiedi_password=lambda: "corta",
        )
        == 1
    )
