"""Composition root: cablaggio tra casi d'uso e adapter di infrastruttura."""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy import Engine

from maneggio.application.health.get_health import GetHealth
from maneggio.application.passeggiata.accedi import Accedi, Esci, VerificaSessione
from maneggio.application.passeggiata.annulla_passeggiata import AnnullaPasseggiata
from maneggio.application.passeggiata.consulta_calendario import ConsultaCalendario
from maneggio.application.passeggiata.consulta_prenotazione import ConsultaPrenotazione
from maneggio.application.passeggiata.disdici_prenotazione import DisdiciPrenotazione
from maneggio.application.passeggiata.elenco_partecipanti import ElencoPartecipanti
from maneggio.application.passeggiata.prenota_passeggiata import PrenotaPasseggiata
from maneggio.domain.passeggiata.ports import InvioMessaggi, Orologio, RepositoryPrenotazioni
from maneggio.infrastructure.accesso.account import SqlAlchemyRepositoryAccount
from maneggio.infrastructure.accesso.password import ScryptHashPassword
from maneggio.infrastructure.accesso.sessioni import SqlAlchemyRepositorySessioni
from maneggio.infrastructure.config import get_settings
from maneggio.infrastructure.db.engine import build_engine
from maneggio.infrastructure.db.health_check import SqlAlchemyHealthCheck
from maneggio.infrastructure.db.passeggiata_repository import SqlAlchemyRepositoryPrenotazioni
from maneggio.infrastructure.messaggi.log import InvioMessaggiNelLog
from maneggio.infrastructure.messaggi.smtp import ConfigurazioneSmtp, InvioMessaggiSmtp
from maneggio.infrastructure.orologio import OrologioDiSistema


@lru_cache
def get_engine() -> Engine:
    return build_engine(get_settings().database_url)


def get_health_use_case() -> GetHealth:
    return GetHealth(SqlAlchemyHealthCheck(get_engine()))


def get_orologio() -> Orologio:
    return OrologioDiSistema()


def get_invio_messaggi() -> InvioMessaggi:
    impostazioni = get_settings()
    if impostazioni.invio_messaggi == "smtp":
        return InvioMessaggiSmtp(
            ConfigurazioneSmtp(
                host=impostazioni.smtp_host,
                porta=impostazioni.smtp_porta,
                mittente=impostazioni.smtp_mittente,
                utente=impostazioni.smtp_utente,
                password=impostazioni.smtp_password,
                starttls=impostazioni.smtp_starttls,
                url_base_link=impostazioni.url_frontend,
            )
        )
    return InvioMessaggiNelLog(impostazioni.url_frontend)


def get_repository_prenotazioni(
    engine: Annotated[Engine, Depends(get_engine)],
) -> RepositoryPrenotazioni:
    return SqlAlchemyRepositoryPrenotazioni(engine)


Repository = Annotated[RepositoryPrenotazioni, Depends(get_repository_prenotazioni)]
OrologioDipendenza = Annotated[Orologio, Depends(get_orologio)]
Messaggi = Annotated[InvioMessaggi, Depends(get_invio_messaggi)]


def get_consulta_calendario(
    orologio: OrologioDipendenza, repository: Repository
) -> ConsultaCalendario:
    return ConsultaCalendario(orologio, repository)


def get_prenota_passeggiata(
    orologio: OrologioDipendenza, repository: Repository, messaggi: Messaggi
) -> PrenotaPasseggiata:
    return PrenotaPasseggiata(orologio, repository, messaggi)


def get_consulta_prenotazione(
    orologio: OrologioDipendenza, repository: Repository
) -> ConsultaPrenotazione:
    return ConsultaPrenotazione(orologio, repository)


def get_disdici_prenotazione(
    orologio: OrologioDipendenza, repository: Repository
) -> DisdiciPrenotazione:
    return DisdiciPrenotazione(orologio, repository)


def get_accedi(
    engine: Annotated[Engine, Depends(get_engine)], orologio: OrologioDipendenza
) -> Accedi:
    return Accedi(
        orologio,
        SqlAlchemyRepositoryAccount(engine),
        SqlAlchemyRepositorySessioni(engine),
        ScryptHashPassword(),
    )


def get_verifica_sessione(
    engine: Annotated[Engine, Depends(get_engine)], orologio: OrologioDipendenza
) -> VerificaSessione:
    return VerificaSessione(orologio, SqlAlchemyRepositorySessioni(engine))


def get_esci(engine: Annotated[Engine, Depends(get_engine)]) -> Esci:
    return Esci(SqlAlchemyRepositorySessioni(engine))


def get_annulla_passeggiata(
    orologio: OrologioDipendenza, repository: Repository, messaggi: Messaggi
) -> AnnullaPasseggiata:
    return AnnullaPasseggiata(orologio, repository, messaggi)


def get_elenco_partecipanti(repository: Repository) -> ElencoPartecipanti:
    return ElencoPartecipanti(repository)
