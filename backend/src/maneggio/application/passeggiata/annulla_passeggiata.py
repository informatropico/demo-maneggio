"""Comando: Annulla passeggiata (solo il Gestore)."""

import logging
from enum import StrEnum

from maneggio.domain.passeggiata.calendario import Passeggiata
from maneggio.domain.passeggiata.personale import Account
from maneggio.domain.passeggiata.ports import (
    InvioMessaggi,
    InvioNonRiuscitoError,
    Orologio,
    RepositoryPrenotazioni,
)
from maneggio.domain.passeggiata.prenotazione import Prenotazione

logger = logging.getLogger(__name__)


class MotivoAnnullamentoRifiutato(StrEnum):
    NON_AUTORIZZATO = "non_autorizzato"
    NON_IN_CALENDARIO = "non_in_calendario"
    PASSEGGIATA_INIZIATA = "passeggiata_iniziata"
    GIA_ANNULLATA = "gia_annullata"


class AnnullamentoRifiutatoError(Exception):
    def __init__(self, motivo: MotivoAnnullamentoRifiutato) -> None:
        super().__init__(motivo.value)
        self.motivo = motivo


class AnnullaPasseggiata:
    def __init__(
        self, orologio: Orologio, repository: RepositoryPrenotazioni, messaggi: InvioMessaggi
    ) -> None:
        self._orologio = orologio
        self._repository = repository
        self._messaggi = messaggi

    def execute(self, account: Account, passeggiata: Passeggiata) -> list[Prenotazione]:
        """Restituisce le Prenotazioni annullate, i cui Ospiti vengono avvisati."""
        if not account.e_gestore:
            raise AnnullamentoRifiutatoError(MotivoAnnullamentoRifiutato.NON_AUTORIZZATO)
        if not passeggiata.e_in_calendario():
            raise AnnullamentoRifiutatoError(MotivoAnnullamentoRifiutato.NON_IN_CALENDARIO)
        if passeggiata.e_iniziata(self._orologio.adesso()):
            raise AnnullamentoRifiutatoError(MotivoAnnullamentoRifiutato.PASSEGGIATA_INIZIATA)
        annullate = self._repository.annulla(passeggiata)
        if annullate is None:
            raise AnnullamentoRifiutatoError(MotivoAnnullamentoRifiutato.GIA_ANNULLATA)
        for prenotazione in annullate:
            try:
                self._messaggi.invia_avviso_annullamento(prenotazione)
            except InvioNonRiuscitoError:
                logger.warning("Avviso non recapitato per la Prenotazione %s", prenotazione.id)
        return annullate
