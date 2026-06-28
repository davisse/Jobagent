"""Point d'entrée FastAPI de JobHunter."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import settings
from .llm import ollama_available
from .routers import offres, profil, recherche


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Best effort : initialise le schéma si une base est configurée.
    if settings.use_db:
        try:
            from .db import get_store

            get_store().init_schema()
        except Exception as exc:  # pragma: no cover - dépend de l'infra
            print(f"[startup] init schéma ignoré : {exc}")
    yield


app = FastAPI(title="JobHunter API", version="0.1.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(offres.router)
app.include_router(profil.router)
app.include_router(recherche.router)


@app.get("/health", tags=["meta"])
def health() -> dict:
    return {
        "status": "ok",
        "db": "postgres" if settings.use_db else "memoire",
        "llm": "ollama" if ollama_available() else "repli_heuristique",
        "adzuna": settings.adzuna_enabled,
    }
