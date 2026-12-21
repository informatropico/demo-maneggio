"""Endpoint del link personale: consultazione e Disdetta, senza account."""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from maneggio.api.dependencies import get_consulta_prenotazione, get_disdici_prenotazione
from maneggio.api.routes.schemi import PrenotazioneOut
from maneggio.application.passeggiata.consulta_prenotazione import (
    ConsultaPrenotazione,
    DettaglioPrenotazione,
)
from maneggio.application.passeggiata.disdici_prenotazione import (
    DisdettaRifiutataError,
    DisdiciPrenotazione,
    MotivoDisdettaRifiutata,
)

router = APIRouter(tags=["link personale"])

_NON_TROVATA = "Link personale non valido"


class DettaglioOut(PrenotazioneOut):
    disdetta_possibile: bool

    @classmethod
    def da_dettaglio(cls, dettaglio: DettaglioPrenotazione) -> DettaglioOut:
        base = PrenotazioneOut.da(dettaglio.prenotazione)
        return cls(**base.model_dump(), disdetta_possibile=dettaglio.disdetta_possibile)


class DisdettaRifiutataOut(BaseModel):
    motivo: str


@router.get("/prenotazioni/{link}", response_model=DettaglioOut)
def consulta_prenotazione(
    link: str, use_case: Annotated[ConsultaPrenotazione, Depends(get_consulta_prenotazione)]
) -> DettaglioOut:
    dettaglio = use_case.execute(link)
    if dettaglio is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, _NON_TROVATA)
    return DettaglioOut.da_dettaglio(dettaglio)


@router.post(
    "/prenotazioni/{link}/disdetta",
    response_model=DettaglioOut,
    responses={409: {"model": DisdettaRifiutataOut}, 404: {"description": _NON_TROVATA}},
)
def disdici_prenotazione(
    link: str, use_case: Annotated[DisdiciPrenotazione, Depends(get_disdici_prenotazione)]
) -> DettaglioOut | JSONResponse:
    try:
        return DettaglioOut.da_dettaglio(use_case.execute(link))
    except DisdettaRifiutataError as rifiuto:
        if rifiuto.motivo is MotivoDisdettaRifiutata.LINK_NON_VALIDO:
            raise HTTPException(status.HTTP_404_NOT_FOUND, _NON_TROVATA) from rifiuto
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=DisdettaRifiutataOut(motivo=rifiuto.motivo.value).model_dump(),
        )
