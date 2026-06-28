"""CLI utilitaire : `python -m app.cli init-db` / `python -m app.cli demo`."""

from __future__ import annotations

import sys

from .db import get_store, new_offre_id
from .models import OffreBrute, Profil
from .service import enregistrer_profil, ingerer_offre

_DEMO_CV = """\
Développeur full-stack JavaScript (React, Next.js, Node, TypeScript).
Explorations LLM locales (Ollama, Qwen). Bases : PostgreSQL, Docker.
Français natif, anglais courant. Basé à Bruxelles. Vise un poste AI Engineer
orienté produit. Contrat souhaité : CDI.
"""

_DEMO_OFFRES = [
    "Software Developer · solutions IA chez Yuma. Stack open source, full stack, "
    "architecture. Python, LLM, RAG. CDI, hybride, Louvain-la-Neuve / Bruxelles. "
    "Français et anglais. Séniorité mid.",
    "Data Engineer chez une fintech à Bruxelles. Spark, Airflow, SQL, Python. "
    "Néerlandais requis. CDI sur site. Part IA moyenne.",
    "Senior Embedded Engineer, C++ firmware, RTOS, secteur industrie/énergie. "
    "Liège, sur site, allemand un plus. 5+ ans d'expérience.",
]


def init_db() -> None:
    get_store().init_schema()
    print("Schéma initialisé.")


def demo() -> None:
    enregistrer_profil(Profil(id=new_offre_id(), cv_texte=_DEMO_CV,
                              preferences={"contrat": "cdi",
                                           "lieux": ["Bruxelles", "Louvain-la-Neuve"],
                                           "langues": ["fr", "en"],
                                           "seniorite": "mid"}))
    for texte in _DEMO_OFFRES:
        o = ingerer_offre(OffreBrute(source="manuel", texte_brut=texte))
        print(f"  {o.score_global:3d}  {o.entreprise or '?':12.12}  {o.titre[:50]}")
    print("Démo ingérée.")


def main() -> None:
    cmd = sys.argv[1] if len(sys.argv) > 1 else "help"
    if cmd == "init-db":
        init_db()
    elif cmd == "demo":
        demo()
    else:
        print("usage: python -m app.cli [init-db|demo]")


if __name__ == "__main__":
    main()
