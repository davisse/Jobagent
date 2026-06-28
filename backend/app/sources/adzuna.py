"""Source Adzuna — API publique gratuite, couvre la Belgique (spec §3 brique 1).

Sans clés configurées (`ADZUNA_APP_ID` / `ADZUNA_APP_KEY`), `fetch()` renvoie
une liste vide plutôt que d'échouer.
"""

from __future__ import annotations

import httpx

from ..config import settings
from ..models import OffreBrute


class AdzunaSource:
    nom = "adzuna"

    def __init__(self, quoi: str = "developer", ou: str = "Belgium",
                 nb: int = 10) -> None:
        self.quoi = quoi
        self.ou = ou
        self.nb = max(1, min(nb, 50))

    def fetch(self) -> list[OffreBrute]:
        if not settings.adzuna_enabled:
            return []
        url = (f"https://api.adzuna.com/v1/api/jobs/"
               f"{settings.adzuna_country}/search/1")
        params = {
            "app_id": settings.adzuna_app_id,
            "app_key": settings.adzuna_app_key,
            "results_per_page": self.nb,
            "what": self.quoi,
            "where": self.ou,
            "content-type": "application/json",
        }
        try:
            r = httpx.get(url, params=params, timeout=30.0)
            r.raise_for_status()
            data = r.json()
        except httpx.HTTPError:
            return []

        offres: list[OffreBrute] = []
        for item in data.get("results", []):
            description = item.get("description", "")
            titre = item.get("title", "")
            entreprise = (item.get("company") or {}).get("display_name", "")
            lieu = (item.get("location") or {}).get("display_name", "")
            texte = "\n".join(filter(None, [titre, entreprise, lieu, description]))
            offres.append(OffreBrute(
                source=self.nom,
                url=item.get("redirect_url"),
                texte_brut=texte,
                titre_hint=titre or None,
                entreprise_hint=entreprise or None,
                lieu_hint=lieu or None,
            ))
        return offres
