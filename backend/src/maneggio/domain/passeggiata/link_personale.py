"""Link personale: dà accesso alla propria Prenotazione senza account."""

import hashlib
import secrets


def nuovo_link() -> str:
    """Token casuale e non prevedibile (N1)."""
    return secrets.token_urlsafe(32)


def impronta(link: str) -> str:
    """Si conserva solo l'impronta del link, mai il link stesso."""
    return hashlib.sha256(link.encode()).hexdigest()
