"""Modèles Pydantic partagés par tout le pipeline."""

from __future__ import annotations

from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import BaseModel, Field

Niveau = Literal["fort", "partiel", "faible"]

# Dimensions scorées (spec §3 brique 4). Ordre = ordre d'affichage de la bande ADN.
DIMENSIONS: tuple[str, ...] = (
    "stack",
    "seniorite",
    "langue",
    "contrat",
    "lieu",
    "part_ia",
)


class OffreBrute(BaseModel):
    """Sortie d'une source de collecte, avant extraction LLM."""

    source: str
    url: str | None = None
    texte_brut: str
    # Indices déjà connus de la source (souvent partiels) — facultatifs.
    titre_hint: str | None = None
    entreprise_hint: str | None = None
    lieu_hint: str | None = None


class OffreExtraite(BaseModel):
    """JSON normalisé produit par la brique d'extraction LLM (spec §3 brique 2)."""

    titre: str = ""
    entreprise: str = ""
    secteur: str = "defaut"
    type_poste: str = "defaut"
    stack: list[str] = Field(default_factory=list)
    seniorite: str = ""
    langues_requises: list[str] = Field(default_factory=list)
    type_contrat: str = ""
    lieu: str = ""
    remote: str = ""
    part_ia_estimee: str = ""


class Scoring(BaseModel):
    """Résultat de la brique de scoring vs CV (spec §3 brique 4)."""

    score_global: int = 0
    scores: dict[str, Niveau] = Field(default_factory=dict)
    explications: dict[str, str] = Field(default_factory=dict)


class OffreEnrichie(BaseModel):
    """Offre complète stockée et renvoyée au frontend."""

    id: UUID
    source: str
    url: str | None = None
    texte_brut: str

    titre: str = ""
    entreprise: str = ""
    secteur: str = "defaut"
    type_poste: str = "defaut"
    stack: list[str] = Field(default_factory=list)
    seniorite: str = ""
    langues: list[str] = Field(default_factory=list)
    type_contrat: str = ""
    lieu: str = ""
    remote: str = ""
    part_ia: str = ""

    score_global: int = 0
    scores: dict[str, Niveau] = Field(default_factory=dict)
    explications: dict[str, str] = Field(default_factory=dict)

    cree_le: datetime | None = None


class Profil(BaseModel):
    id: UUID
    cv_texte: str
    preferences: dict = Field(default_factory=dict)


# --- Corps de requêtes d'API ---


class CollageManuelIn(BaseModel):
    texte: str | None = None
    url: str | None = None


class AdzunaIngestIn(BaseModel):
    quoi: str = "developer"
    ou: str = "Belgium"
    nb: int = 10


class ProfilIn(BaseModel):
    cv_texte: str
    preferences: dict = Field(default_factory=dict)


class RechercheIn(BaseModel):
    requete: str
    limite: int = 20


class RechercheResultat(BaseModel):
    offre: OffreEnrichie
    similarite: float
