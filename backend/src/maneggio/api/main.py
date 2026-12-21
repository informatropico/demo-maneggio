import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from maneggio.api.routes import health, passeggiate, personale, prenotazioni
from maneggio.infrastructure.config import get_settings


def _configura_log() -> None:
    """Uvicorn configura solo i suoi logger: senza questo i log INFO dell'app non si vedono."""
    logger = logging.getLogger("maneggio")
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        gestore = logging.StreamHandler()
        gestore.setFormatter(logging.Formatter("%(levelname)s:     %(name)s · %(message)s"))
        logger.addHandler(gestore)


def create_app() -> FastAPI:
    _configura_log()
    app = FastAPI(title="demo-maneggio API", version="0.1.0")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=get_settings().cors_origins,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(health.router)
    app.include_router(passeggiate.router)
    app.include_router(prenotazioni.router)
    app.include_router(personale.router)
    return app


app = create_app()
