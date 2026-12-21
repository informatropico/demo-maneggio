from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from maneggio.api.routes import health, passeggiate, personale, prenotazioni
from maneggio.infrastructure.config import get_settings


def create_app() -> FastAPI:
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
