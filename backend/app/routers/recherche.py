"""Endpoint recherche sémantique (brique 3) : requête NL -> offres pertinentes."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..models import RechercheIn, RechercheResultat
from ..service import rechercher

router = APIRouter(prefix="/recherche", tags=["recherche"])


@router.post("", response_model=list[RechercheResultat])
def recherche(body: RechercheIn) -> list[RechercheResultat]:
    if not body.requete.strip():
        raise HTTPException(400, "Requête vide.")
    return rechercher(body.requete, max(1, min(body.limite, 100)))
