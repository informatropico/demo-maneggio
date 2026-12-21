"""Area del personale: accesso con account per Gestore e Istruttori."""

from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Response, status
from pydantic import BaseModel

from maneggio.api.dependencies import get_accedi, get_esci, get_verifica_sessione
from maneggio.application.passeggiata.accedi import DURATA_SESSIONE, Accedi, Esci, VerificaSessione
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
