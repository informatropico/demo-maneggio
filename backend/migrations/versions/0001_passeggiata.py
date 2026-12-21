"""Contesto Passeggiata: Passeggiate, Prenotazioni, Partecipanti, account e sessioni.

Revision ID: 0001_passeggiata
Revises:
Create Date: 2026-12-21
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0001_passeggiata"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "passeggiate",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("data", sa.Date(), nullable=False),
        sa.Column("turno", sa.String(length=5), nullable=False),
        sa.Column("posti_occupati", sa.Integer(), nullable=False),
        sa.Column("annullata", sa.Boolean(), nullable=False),
        sa.UniqueConstraint("data", "turno", name="uq_passeggiate_data_turno"),
    )
    op.create_table(
        "prenotazioni",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("passeggiata_id", sa.Integer(), sa.ForeignKey("passeggiate.id"), nullable=False),
        sa.Column("telefono", sa.String(length=50), nullable=False),
        sa.Column("email", sa.String(length=254), nullable=False),
        sa.Column("stato", sa.String(length=20), nullable=False),
        sa.Column("impronta_link", sa.String(length=64), nullable=False, unique=True),
    )
    op.create_index("ix_prenotazioni_passeggiata_id", "prenotazioni", ["passeggiata_id"])
    op.create_table(
        "partecipanti",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column(
            "prenotazione_id", sa.Integer(), sa.ForeignKey("prenotazioni.id"), nullable=False
        ),
        sa.Column("posizione", sa.Integer(), nullable=False),
        sa.Column("nome", sa.String(length=100), nullable=False),
        sa.Column("cognome", sa.String(length=100), nullable=False),
        sa.Column("data_nascita", sa.Date(), nullable=False),
    )
    op.create_index("ix_partecipanti_prenotazione_id", "partecipanti", ["prenotazione_id"])
    op.create_table(
        "account",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("nome_utente", sa.String(length=100), nullable=False, unique=True),
        sa.Column("ruolo", sa.String(length=20), nullable=False),
        sa.Column("hash_password", sa.String(length=255), nullable=False),
    )
    op.create_table(
        "sessioni",
        sa.Column("impronta", sa.String(length=64), primary_key=True),
        sa.Column("account_id", sa.Integer(), sa.ForeignKey("account.id"), nullable=False),
        sa.Column("scade_il", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_sessioni_account_id", "sessioni", ["account_id"])


def downgrade() -> None:
    op.drop_index("ix_sessioni_account_id", table_name="sessioni")
    op.drop_table("sessioni")
    op.drop_table("account")
    op.drop_index("ix_partecipanti_prenotazione_id", table_name="partecipanti")
    op.drop_table("partecipanti")
    op.drop_index("ix_prenotazioni_passeggiata_id", table_name="prenotazioni")
    op.drop_table("prenotazioni")
    op.drop_table("passeggiate")
