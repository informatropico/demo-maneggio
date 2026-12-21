"""Testi delle email all'Ospite."""

from maneggio.domain.passeggiata.calendario import Passeggiata
from maneggio.domain.passeggiata.prenotazione import Prenotazione

_GIORNI = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"]
_MESI = [
    "gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno",
    "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre",
]  # fmt: skip


def descrivi(passeggiata: Passeggiata) -> str:
    d = passeggiata.data
    return (
        f"{_GIORNI[d.weekday()]} {d.day} {_MESI[d.month - 1]} {d.year}, "
        f"{passeggiata.turno.etichetta}"
    )


def url_link(url_base: str, link: str) -> str:
    return f"{url_base.rstrip('/')}/prenotazione/{link}"


def conferma(prenotazione: Prenotazione, url: str) -> tuple[str, str]:
    quando = descrivi(prenotazione.passeggiata)
    elenco = "\n".join(f"- {p.nome} {p.cognome}" for p in prenotazione.partecipanti)
    corpo = (
        f"La tua Prenotazione per la Passeggiata di {quando} è confermata.\n\n"
        f"Partecipanti:\n{elenco}\n\n"
        f"Con questo link personale puoi vedere la Prenotazione e fare la Disdetta "
        f"fino all'inizio della Passeggiata:\n{url}\n\n"
        "Il pagamento si fa al maneggio, alla fine della Passeggiata.\n"
    )
    return f"Prenotazione confermata: {quando}", corpo


def avviso_annullamento(prenotazione: Prenotazione) -> tuple[str, str]:
    quando = descrivi(prenotazione.passeggiata)
    corpo = (
        f"Ci dispiace: il maneggio ha annullato la Passeggiata di {quando}.\n"
        "La tua Prenotazione non è più valida. Puoi prenotare un'altra Passeggiata "
        "dal calendario.\n"
    )
    return f"Passeggiata annullata: {quando}", corpo
