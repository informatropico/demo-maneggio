"""Endpoint pubblici dell'Ospite: calendario e Prenotazione."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from maneggio.api.dependencies import get_consulta_calendario, get_prenota_passeggiata
from maneggio.api.routes.schemi import ErroreOut, PrenotazioneOut, RifiutoOut, turno_da_percorso
from maneggio.application.passeggiata.consulta_calendario import ConsultaCalendario
from maneggio.application.passeggiata.prenota_passeggiata import PrenotaPasseggiata
from maneggio.domain.passeggiata.calendario import Passeggiata
from maneggio.domain.passeggiata.prenotazione import (
    DatiOspite,
    DatiPartecipante,
    PrenotazioneRifiutataError,
    RichiestaPrenotazione,
)

router = APIRouter(tags=["passeggiate"])


class VoceOut(BaseModel):
    data: date
    turno: str
    inizio: str
    fine: str
    posti_liberi: int
    stato: str


class CalendarioOut(BaseModel):
    passeggiate: list[VoceOut]


@router.get("/passeggiate", response_model=CalendarioOut)
def consulta_calendario(
    use_case: Annotated[ConsultaCalendario, Depends(get_consulta_calendario)],
) -> CalendarioOut:
    return CalendarioOut(
        passeggiate=[
            VoceOut(
                data=v.passeggiata.data,
                turno=v.passeggiata.turno.value,
                inizio=f"{v.passeggiata.turno.inizio:%H:%M}",
                fine=f"{v.passeggiata.turno.fine:%H:%M}",
                posti_liberi=v.posti_liberi,
                stato=v.stato.value,
            )
            for v in use_case.execute()
        ]
    )


# I campi mancanti diventano stringhe vuote o None: li segnala il dominio (R7),
# così l'Ospite riceve sempre l'elenco completo dei dati da correggere.
class PartecipanteIn(BaseModel):
    nome: str = ""
    cognome: str = ""
    data_nascita: date | None = None


class OspiteIn(PartecipanteIn):
    telefono: str = ""
    email: str = ""


class PrenotazioneIn(BaseModel):
    ospite: OspiteIn
    altri_partecipanti: list[PartecipanteIn] = []
    informativa_accettata: bool = False


class PrenotazioneConfermataOut(PrenotazioneOut):
    link: str
    conferma_inviata: bool


@router.post(
    "/passeggiate/{data}/{turno}/prenotazioni",
    status_code=status.HTTP_201_CREATED,
    response_model=PrenotazioneConfermataOut,
    responses={422: {"model": RifiutoOut}, 404: {"description": "Turno inesistente"}},
)
def prenota_passeggiata(
    data: date,
    turno: str,
    corpo: PrenotazioneIn,
    use_case: Annotated[PrenotaPasseggiata, Depends(get_prenota_passeggiata)],
) -> PrenotazioneConfermataOut | JSONResponse:
    turno_scelto = turno_da_percorso(turno)
    if turno_scelto is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Turno inesistente")
    richiesta = RichiestaPrenotazione(
        passeggiata=Passeggiata(data, turno_scelto),
        ospite=DatiOspite(
            nome=corpo.ospite.nome,
            cognome=corpo.ospite.cognome,
            data_nascita=corpo.ospite.data_nascita,
            telefono=corpo.ospite.telefono,
            email=corpo.ospite.email,
        ),
        altri_partecipanti=tuple(
            DatiPartecipante(p.nome, p.cognome, p.data_nascita) for p in corpo.altri_partecipanti
        ),
        informativa_accettata=corpo.informativa_accettata,
    )
    try:
        esito = use_case.execute(richiesta)
    except PrenotazioneRifiutataError as rifiuto:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content=RifiutoOut(
                errori=[ErroreOut.da(e) for e in rifiuto.errori],
                posti_liberi=rifiuto.posti_liberi,
            ).model_dump(),
        )
    base = PrenotazioneOut.da(esito.prenotazione)
    return PrenotazioneConfermataOut(
        **base.model_dump(), link=esito.link, conferma_inviata=esito.conferma_inviata
    )
