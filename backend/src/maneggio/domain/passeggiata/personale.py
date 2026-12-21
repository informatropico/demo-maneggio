"""Personale con account: Gestore e Istruttori."""

import secrets
from dataclasses import dataclass
from enum import StrEnum


class Ruolo(StrEnum):
    GESTORE = "gestore"
    ISTRUTTORE = "istruttore"


@dataclass(frozen=True, slots=True)
class Account:
    id: int
    nome_utente: str
    ruolo: Ruolo

    @property
    def e_gestore(self) -> bool:
        return self.ruolo is Ruolo.GESTORE


def nuovo_token_sessione() -> str:
    return secrets.token_urlsafe(32)
