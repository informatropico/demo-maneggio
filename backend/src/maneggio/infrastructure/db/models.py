"""Modelli ORM del contesto Passeggiata. Restano nell'infrastruttura."""

from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from maneggio.infrastructure.db.engine import Base


class PasseggiataModel(Base):
    __tablename__ = "passeggiate"
    __table_args__ = (UniqueConstraint("data", "turno", name="uq_passeggiate_data_turno"),)

    id: Mapped[int] = mapped_column(primary_key=True)
    data: Mapped[date] = mapped_column(Date)
    turno: Mapped[str] = mapped_column(String(5))
    posti_occupati: Mapped[int] = mapped_column(default=0)
    annullata: Mapped[bool] = mapped_column(default=False)


class PrenotazioneModel(Base):
    __tablename__ = "prenotazioni"

    id: Mapped[int] = mapped_column(primary_key=True)
    passeggiata_id: Mapped[int] = mapped_column(ForeignKey("passeggiate.id"), index=True)
    telefono: Mapped[str] = mapped_column(String(50))
    email: Mapped[str] = mapped_column(String(254))
    stato: Mapped[str] = mapped_column(String(20))
    impronta_link: Mapped[str] = mapped_column(String(64), unique=True)

    passeggiata: Mapped[PasseggiataModel] = relationship()
    partecipanti: Mapped[list[PartecipanteModel]] = relationship(
        order_by="PartecipanteModel.posizione", cascade="all, delete-orphan"
    )


class PartecipanteModel(Base):
    __tablename__ = "partecipanti"

    id: Mapped[int] = mapped_column(primary_key=True)
    prenotazione_id: Mapped[int] = mapped_column(ForeignKey("prenotazioni.id"), index=True)
    posizione: Mapped[int]
    nome: Mapped[str] = mapped_column(String(100))
    cognome: Mapped[str] = mapped_column(String(100))
    data_nascita: Mapped[date] = mapped_column(Date)


class AccountModel(Base):
    __tablename__ = "account"

    id: Mapped[int] = mapped_column(primary_key=True)
    nome_utente: Mapped[str] = mapped_column(String(100), unique=True)
    ruolo: Mapped[str] = mapped_column(String(20))
    hash_password: Mapped[str] = mapped_column(String(255))


class SessioneModel(Base):
    __tablename__ = "sessioni"

    impronta: Mapped[str] = mapped_column(String(64), primary_key=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("account.id"), index=True)
    scade_il: Mapped[datetime] = mapped_column(DateTime(timezone=True))
