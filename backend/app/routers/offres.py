"""Endpoints offres : ingestion (Adzuna / manuel) + consultation."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, HTTPException

from ..models import AdzunaIngestIn, CollageManuelIn, OffreEnrichie
from ..service import ingerer_offre, ingerer_source
from ..sources import AdzunaSource, ManuelSource
from ..sources.base import Source

router = APIRouter(prefix="/offres", tags=["offres"])


@router.get("", response_model=list[OffreEnrichie])
def lister(limite: int = 100) -> list[OffreEnrichie]:
    from ..db import get_store

    return get_store().list_offres(limite)


@router.get("/{oid}", response_model=OffreEnrichie)
def detail(oid: UUID) -> OffreEnrichie:
    from ..db import get_store

    offre = get_store().get_offre(oid)
    if offre is None:
        raise HTTPException(404, "Offre introuvable")
    return offre


@router.post("/ingest/manuel", response_model=OffreEnrichie)
def ingest_manuel(body: CollageManuelIn) -> OffreEnrichie:
    source: Source = ManuelSource(texte=body.texte, url=body.url)
    offres = ingerer_source(source)
    if not offres:
        raise HTTPException(400, "Aucun texte exploitable (texte ou URL vide).")
    return offres[0]


@router.post("/ingest/adzuna", response_model=list[OffreEnrichie])
def ingest_adzuna(body: AdzunaIngestIn) -> list[OffreEnrichie]:
    from ..config import settings

    if not settings.adzuna_enabled:
        raise HTTPException(
            400, "Adzuna non configuré (ADZUNA_APP_ID / ADZUNA_APP_KEY manquants)."
        )
    source: Source = AdzunaSource(quoi=body.quoi, ou=body.ou, nb=body.nb)
    return ingerer_source(source)
