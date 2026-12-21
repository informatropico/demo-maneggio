"""Adapter SQLAlchemy di RepositoryPrenotazioni."""

from datetime import date
from typing import Any, cast

from sqlalchemy import CursorResult, Engine, select, update
from sqlalchemy.dialects import postgresql, sqlite
from sqlalchemy.orm import Session, selectinload

from maneggio.domain.passeggiata.calendario import CAPIENZA, Passeggiata, Turno
from maneggio.domain.passeggiata.ports import SituazionePasseggiata
from maneggio.domain.passeggiata.prenotazione import (
    DatiPartecipante,
    Prenotazione,
    RichiestaPrenotazione,
    StatoPrenotazione,
)
from maneggio.infrastructure.db.engine import build_session_factory
from maneggio.infrastructure.db.models import (
    PartecipanteModel,
    PasseggiataModel,
    PrenotazioneModel,
)


def _a_dominio(modello: PrenotazioneModel) -> Prenotazione:
    return Prenotazione(
        id=modello.id,
        passeggiata=Passeggiata(modello.passeggiata.data, Turno(modello.passeggiata.turno)),
        telefono=modello.telefono,
        email=modello.email,
        partecipanti=tuple(
            DatiPartecipante(p.nome, p.cognome, p.data_nascita) for p in modello.partecipanti
        ),
        stato=StatoPrenotazione(modello.stato),
    )


def _della_passeggiata(passeggiata: Passeggiata) -> Any:
    return (PasseggiataModel.data == passeggiata.data) & (
        PasseggiataModel.turno == passeggiata.turno.value
    )


def _con_relazioni() -> Any:
    return select(PrenotazioneModel).options(
        selectinload(PrenotazioneModel.passeggiata), selectinload(PrenotazioneModel.partecipanti)
    )


class SqlAlchemyRepositoryPrenotazioni:
    def __init__(self, engine: Engine) -> None:
        self._sessioni = build_session_factory(engine)

    def _crea_se_manca(self, sessione: Session, passeggiata: Passeggiata) -> None:
        """Primo comando della transazione: una scrittura, così SQLite prende subito il lock."""
        valori = {
            "data": passeggiata.data,
            "turno": passeggiata.turno.value,
            "posti_occupati": 0,
            "annullata": False,
        }
        indice = ["data", "turno"]
        if sessione.get_bind().dialect.name == "postgresql":
            comando: Any = (
                postgresql.insert(PasseggiataModel)
                .values(valori)
                .on_conflict_do_nothing(index_elements=indice)
            )
        else:
            comando = (
                sqlite.insert(PasseggiataModel)
                .values(valori)
                .on_conflict_do_nothing(index_elements=indice)
            )
        sessione.execute(comando)

    def _id_passeggiata(self, sessione: Session, passeggiata: Passeggiata) -> int:
        return sessione.scalars(
            select(PasseggiataModel.id).where(_della_passeggiata(passeggiata))
        ).one()

    def situazioni(self, dal: date, al: date) -> dict[Passeggiata, SituazionePasseggiata]:
        with self._sessioni() as sessione:
            righe = sessione.scalars(
                select(PasseggiataModel).where(PasseggiataModel.data.between(dal, al))
            )
            return {
                Passeggiata(r.data, Turno(r.turno)): SituazionePasseggiata(
                    r.posti_occupati, r.annullata
                )
                for r in righe
            }

    def situazione(self, passeggiata: Passeggiata) -> SituazionePasseggiata:
        with self._sessioni() as sessione:
            riga = sessione.scalars(
                select(PasseggiataModel).where(_della_passeggiata(passeggiata))
            ).one_or_none()
            if riga is None:
                return SituazionePasseggiata()
            return SituazionePasseggiata(riga.posti_occupati, riga.annullata)

    def registra(self, richiesta: RichiestaPrenotazione, impronta_link: str) -> Prenotazione | None:
        quanti = len(richiesta.partecipanti)
        with self._sessioni.begin() as sessione:
            self._crea_se_manca(sessione, richiesta.passeggiata)
            occupazione = cast(
                CursorResult[Any],
                sessione.execute(
                    update(PasseggiataModel)
                    .where(
                        _della_passeggiata(richiesta.passeggiata),
                        PasseggiataModel.annullata.is_(False),
                        PasseggiataModel.posti_occupati + quanti <= CAPIENZA,
                    )
                    .values(posti_occupati=PasseggiataModel.posti_occupati + quanti)
                ),
            )
            if occupazione.rowcount != 1:
                return None
            modello = PrenotazioneModel(
                passeggiata_id=self._id_passeggiata(sessione, richiesta.passeggiata),
                telefono=richiesta.ospite.telefono.strip(),
                email=richiesta.ospite.email.strip(),
                stato=StatoPrenotazione.CONFERMATA.value,
                impronta_link=impronta_link,
                partecipanti=[
                    PartecipanteModel(
                        posizione=i,
                        nome=p.nome.strip(),
                        cognome=p.cognome.strip(),
                        data_nascita=p.data_nascita,
                    )
                    for i, p in enumerate(richiesta.partecipanti)
                ],
            )
            sessione.add(modello)
            sessione.flush()
            sessione.refresh(modello, ["passeggiata"])
            return _a_dominio(modello)

    def trova_per_link(self, impronta_link: str) -> Prenotazione | None:
        with self._sessioni() as sessione:
            modello = sessione.scalars(
                _con_relazioni().where(PrenotazioneModel.impronta_link == impronta_link)
            ).one_or_none()
            return None if modello is None else _a_dominio(modello)

    def disdici(self, prenotazione_id: int) -> bool:
        with self._sessioni.begin() as sessione:
            cambio = cast(
                CursorResult[Any],
                sessione.execute(
                    update(PrenotazioneModel)
                    .where(
                        PrenotazioneModel.id == prenotazione_id,
                        PrenotazioneModel.stato == StatoPrenotazione.CONFERMATA.value,
                    )
                    .values(stato=StatoPrenotazione.DISDETTA.value)
                ),
            )
            if cambio.rowcount != 1:
                return False
            modello = sessione.get_one(PrenotazioneModel, prenotazione_id)
            sessione.execute(
                update(PasseggiataModel)
                .where(PasseggiataModel.id == modello.passeggiata_id)
                .values(posti_occupati=PasseggiataModel.posti_occupati - len(modello.partecipanti))
            )
            return True

    def annulla(self, passeggiata: Passeggiata) -> list[Prenotazione] | None:
        with self._sessioni.begin() as sessione:
            self._crea_se_manca(sessione, passeggiata)
            cambio = cast(
                CursorResult[Any],
                sessione.execute(
                    update(PasseggiataModel)
                    .where(_della_passeggiata(passeggiata), PasseggiataModel.annullata.is_(False))
                    .values(annullata=True, posti_occupati=0)
                ),
            )
            if cambio.rowcount != 1:
                return None
            confermate = list(
                sessione.scalars(
                    _con_relazioni()
                    .join(PrenotazioneModel.passeggiata)
                    .where(
                        _della_passeggiata(passeggiata),
                        PrenotazioneModel.stato == StatoPrenotazione.CONFERMATA.value,
                    )
                )
            )
            for modello in confermate:
                modello.stato = StatoPrenotazione.ANNULLATA.value
            return [_a_dominio(m) for m in confermate]

    def prenotazioni_confermate(self, passeggiata: Passeggiata) -> list[Prenotazione]:
        with self._sessioni() as sessione:
            modelli = sessione.scalars(
                _con_relazioni()
                .join(PrenotazioneModel.passeggiata)
                .where(
                    _della_passeggiata(passeggiata),
                    PrenotazioneModel.stato == StatoPrenotazione.CONFERMATA.value,
                )
                .order_by(PrenotazioneModel.id)
            )
            return [_a_dominio(m) for m in modelli]
