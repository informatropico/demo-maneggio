"""Area del personale: accesso con account per Gestore e Istruttori."""

from datetime import date
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from maneggio.api.dependencies import (
    get_accedi,
    get_annulla_passeggiata,
    get_elenco_partecipanti,
    get_esci,
    get_verifica_sessione,
)
from maneggio.api.routes.schemi import PartecipanteOut, PasseggiataRef, turno_da_percorso
from maneggio.application.passeggiata.accedi import DURATA_SESSIONE, Accedi, Esci, VerificaSessione
from maneggio.application.passeggiata.annulla_passeggiata import (
    AnnullamentoRifiutatoError,
    AnnullaPasseggiata,
    MotivoAnnullamentoRifiutato,
)
from maneggio.application.passeggiata.elenco_partecipanti import ElencoPartecipanti
from maneggio.domain.passeggiata.calendario import Passeggiata
from maneggio.domain.passeggiata.personale import Account
from maneggio.infrastructure.config import get_settings

router = APIRouter(prefix="/personale", tags=["personale"])

COOKIE_SESSIONE = "sessione"


class CredenzialiIn(BaseModel):
    nome_utente: str
    password: str


class AccountOut(BaseModel):
    nome_utente: str
    ruolo: str

    @classmethod
    def da(cls, account: Account) -> AccountOut:
        return cls(nome_utente=account.nome_utente, ruolo=account.ruolo.value)


def account_corrente(
    use_case: Annotated[VerificaSessione, Depends(get_verifica_sessione)],
    sessione: Annotated[str | None, Cookie()] = None,
) -> Account:
    """R30: senza una sessione valida del personale non si vede nessun dato."""
    account = use_case.execute(sessione) if sessione else None
    if account is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Accesso riservato al personale")
    return account


AccountCorrente = Annotated[Account, Depends(account_corrente)]


@router.post("/accesso", response_model=AccountOut, responses={401: {}})
def accedi(
    credenziali: CredenzialiIn,
    response: Response,
    use_case: Annotated[Accedi, Depends(get_accedi)],
) -> AccountOut:
    sessione = use_case.execute(credenziali.nome_utente, credenziali.password)
    if sessione is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Nome utente o password non validi")
    response.set_cookie(
        COOKIE_SESSIONE,
        sessione.token,
        max_age=int(DURATA_SESSIONE.total_seconds()),
        httponly=True,
        samesite="lax",
        secure=get_settings().cookie_sicuro,
    )
    return AccountOut.da(sessione.account)


@router.post("/uscita", status_code=status.HTTP_204_NO_CONTENT)
def esci(
    response: Response,
    use_case: Annotated[Esci, Depends(get_esci)],
    sessione: Annotated[str | None, Cookie()] = None,
) -> None:
    if sessione:
        use_case.execute(sessione)
    response.delete_cookie(COOKIE_SESSIONE)


@router.get("/io", response_model=AccountOut, responses={401: {}})
def io(account: AccountCorrente) -> AccountOut:
    return AccountOut.da(account)


def passeggiata_da_percorso(data: date, turno: str) -> Passeggiata:
    turno_scelto = turno_da_percorso(turno)
    if turno_scelto is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Turno inesistente")
    return Passeggiata(data, turno_scelto)


PasseggiataDalPercorso = Annotated[Passeggiata, Depends(passeggiata_da_percorso)]


class ContattoOut(BaseModel):
    email: str
    telefono: str


class AnnullamentoOut(BaseModel):
    ospiti_avvisati: int
    # Avvisi non recapitati: il Gestore contatta questi Ospiti a mano.
    avvisi_non_recapitati: list[ContattoOut]


class AnnullamentoRifiutatoOut(BaseModel):
    motivo: str


@router.post(
    "/passeggiate/{data}/{turno}/annullamento",
    response_model=AnnullamentoOut,
    responses={401: {}, 403: {}, 409: {"model": AnnullamentoRifiutatoOut}},
)
def annulla_passeggiata(
    passeggiata: PasseggiataDalPercorso,
    account: AccountCorrente,
    use_case: Annotated[AnnullaPasseggiata, Depends(get_annulla_passeggiata)],
) -> AnnullamentoOut | JSONResponse:
    try:
        esito = use_case.execute(account, passeggiata)
    except AnnullamentoRifiutatoError as rifiuto:
        if rifiuto.motivo is MotivoAnnullamentoRifiutato.NON_AUTORIZZATO:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN, "Solo il Gestore annulla una Passeggiata"
            ) from rifiuto
        return JSONResponse(
            status_code=status.HTTP_409_CONFLICT,
            content=AnnullamentoRifiutatoOut(motivo=rifiuto.motivo.value).model_dump(),
        )
    return AnnullamentoOut(
        ospiti_avvisati=len(esito.avvisate),
        avvisi_non_recapitati=[
            ContattoOut(email=p.email, telefono=p.telefono) for p in esito.non_recapitate
        ],
    )


class PrenotazioneDelPersonaleOut(BaseModel):
    id: int
    telefono: str
    email: str
    partecipanti: list[PartecipanteOut]


class ElencoOut(BaseModel):
    passeggiata: PasseggiataRef
    annullata: bool
    posti_liberi: int
    prenotazioni: list[PrenotazioneDelPersonaleOut]


@router.get(
    "/passeggiate/{data}/{turno}/partecipanti", response_model=ElencoOut, responses={401: {}}
)
def elenco_partecipanti(
    passeggiata: PasseggiataDalPercorso,
    account: AccountCorrente,
    use_case: Annotated[ElencoPartecipanti, Depends(get_elenco_partecipanti)],
) -> ElencoOut:
    elenco = use_case.execute(account, passeggiata)
    return ElencoOut(
        passeggiata=PasseggiataRef.da(elenco.passeggiata),
        annullata=elenco.annullata,
        posti_liberi=elenco.posti_liberi,
        prenotazioni=[
            PrenotazioneDelPersonaleOut(
                id=p.id,
                telefono=p.telefono,
                email=p.email,
                partecipanti=[
                    PartecipanteOut(nome=x.nome, cognome=x.cognome, data_nascita=x.data_nascita)
                    for x in p.partecipanti
                ],
            )
            for p in elenco.prenotazioni
        ],
    )
