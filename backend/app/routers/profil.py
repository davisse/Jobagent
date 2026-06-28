"""Endpoints profil : enregistrer le CV + préférences, le consulter."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException

from ..db import new_offre_id
from ..models import Profil, ProfilIn
from ..service import enregistrer_profil

router = APIRouter(prefix="/profil", tags=["profil"])


@router.put("", response_model=Profil)
@router.post("", response_model=Profil)
def definir(body: ProfilIn) -> Profil:
    if not body.cv_texte.strip():
        raise HTTPException(400, "cv_texte vide.")
    profil = Profil(id=new_offre_id(), cv_texte=body.cv_texte,
                    preferences=body.preferences)
    return enregistrer_profil(profil)


@router.get("", response_model=Profil)
def consulter() -> Profil:
    from ..db import get_store

    profil = get_store().get_profil()
    if profil is None:
        raise HTTPException(404, "Aucun profil enregistré.")
    return profil
