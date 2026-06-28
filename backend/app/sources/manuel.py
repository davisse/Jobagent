"""Source « collage manuel » : l'utilisateur colle un texte ou une URL d'offre."""

from __future__ import annotations

import re

import httpx

from ..models import OffreBrute


class ManuelSource:
    nom = "manuel"

    def __init__(self, texte: str | None = None, url: str | None = None) -> None:
        self.texte = texte
        self.url = url

    def fetch(self) -> list[OffreBrute]:
        texte = self.texte
        if not texte and self.url:
            texte = _telecharger(self.url)
        if not texte or not texte.strip():
            return []
        return [OffreBrute(source=self.nom, url=self.url, texte_brut=texte.strip())]


def _telecharger(url: str) -> str:
    """Récupère le texte d'une page (best effort, dé-balisé grossièrement)."""
    try:
        r = httpx.get(url, timeout=20.0, follow_redirects=True,
                      headers={"User-Agent": "JobHunter/0.1"})
        r.raise_for_status()
    except httpx.HTTPError:
        return ""
    html = r.text
    html = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html,
                  flags=re.DOTALL | re.IGNORECASE)
    texte = re.sub(r"<[^>]+>", " ", html)
    texte = re.sub(r"&[a-z]+;", " ", texte)
    return re.sub(r"\s+", " ", texte).strip()
