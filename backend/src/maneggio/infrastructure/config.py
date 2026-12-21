from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

_REPO_ROOT = Path(__file__).resolve().parents[4]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=_REPO_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = "sqlite:///./maneggio.db"
    cors_origins: list[str] = ["http://localhost:5173"]
    # Indirizzo pubblico del frontend: serve per comporre il link personale nelle email.
    url_frontend: str = "http://localhost:5173/#"
    # In produzione (HTTPS) il cookie di sessione del personale va marcato Secure.
    cookie_sicuro: bool = False

    # Invio messaggi all'Ospite: "log" in sviluppo, "smtp" nell'uso reale.
    invio_messaggi: Literal["log", "smtp"] = "log"
    smtp_host: str = "localhost"
    smtp_porta: int = 587
    smtp_mittente: str = "passeggiate@maneggio.example"
    smtp_utente: str = ""
    smtp_password: str = ""
    smtp_starttls: bool = True


@lru_cache
def get_settings() -> Settings:
    return Settings()
