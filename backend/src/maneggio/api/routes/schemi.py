"""Schemi HTTP condivisi del contesto Passeggiata."""

from datetime import date

from pydantic import BaseModel

from maneggio.domain.passeggiata.calendario import Passeggiata, Turno
from maneggio.domain.passeggiata.prenotazione import Errore, Prenotazione


class PasseggiataRef(BaseModel):
    data: date
    turno: str

    @classmethod
    def da(cls, passeggiata: Passeggiata) -> PasseggiataRef:
        return cls(data=passeggiata.data, turno=passeggiata.turno.value)


class PartecipanteOut(BaseModel):
    nome: str
    cognome: str
    data_nascita: date | None


class ErroreOut(BaseModel):
    motivo: str
    campo: str | None

    @classmethod
    def da(cls, errore: Errore) -> ErroreOut:
        return cls(motivo=errore.motivo.value, campo=errore.campo)


class RifiutoOut(BaseModel):
    errori: list[ErroreOut]
    posti_liberi: int | None = None


class PrenotazioneOut(BaseModel):
    id: int
    passeggiata: PasseggiataRef
    stato: str
    telefono: str
    email: str
    partecipanti: list[PartecipanteOut]

    @classmethod
    def da(cls, prenotazione: Prenotazione) -> PrenotazioneOut:
        return cls(
            id=prenotazione.id,
            passeggiata=PasseggiataRef.da(prenotazione.passeggiata),
            stato=prenotazione.stato.value,
            telefono=prenotazione.telefono,
            email=prenotazione.email,
            partecipanti=[
                PartecipanteOut(nome=p.nome, cognome=p.cognome, data_nascita=p.data_nascita)
                for p in prenotazione.partecipanti
            ],
        )


def turno_da_percorso(valore: str) -> Turno | None:
    try:
        return Turno(valore)
    except ValueError:
        return None
