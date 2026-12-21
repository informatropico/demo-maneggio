"""Port del contesto Passeggiata: li implementa l'infrastruttura."""

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

from maneggio.domain.passeggiata.calendario import Passeggiata
from maneggio.domain.passeggiata.personale import Account, Ruolo
from maneggio.domain.passeggiata.prenotazione import Prenotazione, RichiestaPrenotazione


class Orologio(Protocol):
    """Fornisce l'istante corrente, con fuso orario."""

    def adesso(self) -> datetime: ...


@dataclass(frozen=True, slots=True)
class SituazionePasseggiata:
    """Ciò che si sa di una Passeggiata oltre a data e Turno."""

    posti_occupati: int = 0
    annullata: bool = False


class RepositoryPrenotazioni(Protocol):
    def situazioni(self, dal: date, al: date) -> dict[Passeggiata, SituazionePasseggiata]:
        """Solo le Passeggiate con Prenotazioni o annullate; le altre sono libere."""
        ...

    def situazione(self, passeggiata: Passeggiata) -> SituazionePasseggiata: ...

    def registra(self, richiesta: RichiestaPrenotazione, impronta_link: str) -> Prenotazione | None:
        """Occupa i posti e salva la Prenotazione in un solo passo atomico.

        Restituisce None se i posti non bastano o la Passeggiata è annullata (R16).
        """
        ...

    def trova_per_link(self, impronta_link: str) -> Prenotazione | None: ...

    def disdici(self, prenotazione_id: int) -> bool:
        """Disdice una Prenotazione confermata e libera i posti; False se non era confermata."""
        ...

    def annulla(self, passeggiata: Passeggiata) -> list[Prenotazione] | None:
        """Annulla la Passeggiata e le sue Prenotazioni confermate, che restituisce.

        Restituisce None se era già annullata.
        """
        ...

    def prenotazioni_confermate(self, passeggiata: Passeggiata) -> list[Prenotazione]: ...


class InvioNonRiuscitoError(Exception):
    """Il messaggio non è stato recapitato."""


class InvioMessaggi(Protocol):
    """Recapita all'Ospite la conferma e l'avviso di Annullamento."""

    def invia_conferma(self, prenotazione: Prenotazione, link: str) -> None: ...

    def invia_avviso_annullamento(self, prenotazione: Prenotazione) -> None: ...


class HashPassword(Protocol):
    def calcola(self, password: str) -> str: ...

    def verifica(self, password: str, hash_password: str) -> bool: ...


class NomeUtenteGiaUsatoError(Exception):
    pass


class RepositoryAccount(Protocol):
    def trova_credenziali(self, nome_utente: str) -> tuple[Account, str] | None:
        """L'account e l'hash della sua password."""
        ...

    def aggiungi(self, nome_utente: str, ruolo: Ruolo, hash_password: str) -> Account:
        """Solleva NomeUtenteGiaUsatoError se il nome utente esiste già."""
        ...


class RepositorySessioni(Protocol):
    def crea(self, impronta_token: str, account_id: int, scade_il: datetime) -> None: ...

    def trova_account(self, impronta_token: str, adesso: datetime) -> Account | None:
        """L'account della sessione, se esiste e non è scaduta."""
        ...

    def elimina(self, impronta_token: str) -> None: ...
