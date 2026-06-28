"""Interface commune des sources : chaque source expose `fetch()`."""

from __future__ import annotations

from typing import Protocol

from ..models import OffreBrute


class Source(Protocol):
    """Toute source de collecte implémente cette interface (spec §3 brique 1)."""

    nom: str

    def fetch(self) -> list[OffreBrute]:
        """Récupère des offres brutes, prêtes pour l'extraction LLM."""
        ...
