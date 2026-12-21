"""Prenotazione: dati richiesti, regole di validità, stati."""

import re
from dataclasses import dataclass
from datetime import date, datetime
from enum import StrEnum

from maneggio.domain.passeggiata.calendario import CAPIENZA, Passeggiata, oggi_in_italia

_EMAIL = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


class Motivo(StrEnum):
    """Motivo per cui una Prenotazione viene rifiutata."""

    DATO_MANCANTE = "dato_mancante"
    EMAIL_NON_VALIDA = "email_non_valida"
    DATA_NASCITA_FUTURA = "data_nascita_futura"
    TROPPI_PARTECIPANTI = "troppi_partecipanti"
    INFORMATIVA_NON_ACCETTATA = "informativa_non_accettata"
    NON_IN_CALENDARIO = "non_in_calendario"
    FUORI_FINESTRA = "fuori_finestra"
    PASSEGGIATA_ANNULLATA = "passeggiata_annullata"
    PASSEGGIATA_INIZIATA = "passeggiata_iniziata"
    POSTI_INSUFFICIENTI = "posti_insufficienti"


@dataclass(frozen=True, slots=True)
class Errore:
    motivo: Motivo
    campo: str | None = None


class PrenotazioneRifiutataError(Exception):
    def __init__(self, errori: list[Errore], posti_liberi: int | None = None) -> None:
        super().__init__(", ".join(e.motivo for e in errori))
        self.errori = errori
        self.posti_liberi = posti_liberi


@dataclass(frozen=True, slots=True)
class DatiPartecipante:
    nome: str
    cognome: str
    data_nascita: date | None


@dataclass(frozen=True, slots=True)
class DatiOspite:
    """L'Ospite: Partecipante che prenota e lascia i suoi contatti."""

    nome: str
    cognome: str
    data_nascita: date | None
    telefono: str
    email: str

    @property
    def come_partecipante(self) -> DatiPartecipante:
        return DatiPartecipante(self.nome, self.cognome, self.data_nascita)


@dataclass(frozen=True, slots=True)
class RichiestaPrenotazione:
    passeggiata: Passeggiata
    ospite: DatiOspite
    altri_partecipanti: tuple[DatiPartecipante, ...]
    informativa_accettata: bool

    @property
    def partecipanti(self) -> tuple[DatiPartecipante, ...]:
        """L'Ospite è sempre il primo Partecipante."""
        return (self.ospite.come_partecipante, *self.altri_partecipanti)


class StatoPrenotazione(StrEnum):
    CONFERMATA = "confermata"
    DISDETTA = "disdetta"
    ANNULLATA = "annullata"


@dataclass(frozen=True, slots=True)
class Prenotazione:
    id: int
    passeggiata: Passeggiata
    telefono: str
    email: str
    partecipanti: tuple[DatiPartecipante, ...]
    stato: StatoPrenotazione


def _vuoto(valore: str) -> bool:
    return not valore.strip()


def _errori_passeggiata(
    passeggiata: Passeggiata, adesso: datetime, annullata: bool
) -> list[Errore]:
    if not passeggiata.e_in_calendario():
        return [Errore(Motivo.NON_IN_CALENDARIO)]
    if annullata:
        return [Errore(Motivo.PASSEGGIATA_ANNULLATA)]
    if passeggiata.e_iniziata(adesso):
        return [Errore(Motivo.PASSEGGIATA_INIZIATA)]
    if not passeggiata.e_nella_finestra(oggi_in_italia(adesso)):
        return [Errore(Motivo.FUORI_FINESTRA)]
    return []


def _errori_ospite(ospite: DatiOspite) -> list[Errore]:
    errori = [
        Errore(Motivo.DATO_MANCANTE, f"ospite.{campo}")
        for campo, valore in (
            ("nome", ospite.nome),
            ("cognome", ospite.cognome),
            ("telefono", ospite.telefono),
            ("email", ospite.email),
        )
        if _vuoto(valore)
    ]
    if not _vuoto(ospite.email) and not _EMAIL.match(ospite.email.strip()):
        errori.append(Errore(Motivo.EMAIL_NON_VALIDA, "ospite.email"))
    return errori


def _errori_partecipanti(richiesta: RichiestaPrenotazione, oggi: date) -> list[Errore]:
    errori: list[Errore] = []
    if len(richiesta.partecipanti) > CAPIENZA:
        errori.append(Errore(Motivo.TROPPI_PARTECIPANTI, "partecipanti"))
    for indice, partecipante in enumerate(richiesta.partecipanti):
        radice = "ospite" if indice == 0 else f"partecipanti.{indice}"
        if indice > 0:
            errori.extend(
                Errore(Motivo.DATO_MANCANTE, f"{radice}.{campo}")
                for campo, valore in (
                    ("nome", partecipante.nome),
                    ("cognome", partecipante.cognome),
                )
                if _vuoto(valore)
            )
        if partecipante.data_nascita is None:
            errori.append(Errore(Motivo.DATO_MANCANTE, f"{radice}.data_nascita"))
        elif partecipante.data_nascita > oggi:
            errori.append(Errore(Motivo.DATA_NASCITA_FUTURA, f"{radice}.data_nascita"))
    return errori


def valida_richiesta(
    richiesta: RichiestaPrenotazione, *, adesso: datetime, annullata: bool
) -> list[Errore]:
    """Tutti i motivi per cui la richiesta va rifiutata; lista vuota se è valida.

    La disponibilità dei posti si verifica dopo, insieme all'occupazione (R16).
    """
    errori = _errori_passeggiata(richiesta.passeggiata, adesso, annullata)
    errori += _errori_ospite(richiesta.ospite)
    errori += _errori_partecipanti(richiesta, oggi_in_italia(adesso))
    if not richiesta.informativa_accettata:
        errori.append(Errore(Motivo.INFORMATIVA_NON_ACCETTATA, "informativa_accettata"))
    return errori
