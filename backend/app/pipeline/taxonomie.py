"""Vocabulaire contrôlé partagé extraction ↔ scoring ↔ vignette.

Les valeurs de `secteur` et `type_poste` correspondent EXACTEMENT aux clés des
tables palette/motif du frontend (spec §5), pour que la vignette soit cohérente.
"""

from __future__ import annotations

# secteur -> mots-clés déclencheurs (heuristique de repli)
SECTEURS: dict[str, list[str]] = {
    "conseil_ia": ["intelligence artificielle", "ia", "machine learning", "ml",
                   "genai", "llm", "data science", "ai services", "conseil ia"],
    "fintech": ["fintech", "banque", "bank", "finance", "paiement", "payment",
                "trading", "assurance", "insurance"],
    "esn": ["esn", "ssii", "consulting it", "régie", "infogérance",
            "société de services"],
    "energie": ["énergie", "energie", "energy", "industrie", "industriel",
                "manufacturing", "utilities", "pétrole", "renouvelable"],
    "sante": ["santé", "sante", "health", "biotech", "pharma", "médical",
              "medical", "hospital", "clinique"],
    "startup": ["startup", "scale-up", "scaleup", "produit", "product", "saas",
                "early stage", "seed"],
}

# type_poste -> mots-clés
TYPES_POSTE: dict[str, list[str]] = {
    "ia_pure": ["llm", "genai", "machine learning engineer", "ml engineer",
                "ai engineer", "deep learning", "nlp", "modèle", "fine-tuning",
                "rag", "ingénieur ia"],
    "data": ["data engineer", "data scientist", "etl", "pipeline de données",
             "analytics", "bi ", "data analyst", "spark", "airflow"],
    "consulting": ["consultant", "consulting", "mission", "multi-projets",
                   "client", "régie"],
    "fullstack": ["full stack", "full-stack", "fullstack", "front", "back",
                  "react", "node", "web developer", "développeur web", "api"],
    "embarque": ["embarqué", "embedded", "firmware", "système temps réel",
                 "microcontrôleur", "iot", "rtos", "c++ embarqué"],
}

# Technologies repérées pour le champ `stack`.
STACK_TERMS: list[str] = [
    "python", "javascript", "typescript", "react", "next.js", "nextjs", "node",
    "fastapi", "django", "flask", "java", "spring", "go", "golang", "rust",
    "c++", "c#", ".net", "sql", "postgresql", "mongodb", "redis", "docker",
    "kubernetes", "k8s", "aws", "gcp", "azure", "terraform", "pytorch",
    "tensorflow", "langchain", "llamaindex", "ollama", "huggingface",
    "pgvector", "spark", "kafka", "airflow", "graphql", "rest", "git",
    "open source", "full stack", "architecture", "microservices", "ci/cd",
]

SENIORITE_TERMS: dict[str, list[str]] = {
    "junior": ["junior", "débutant", "graduate", "stagiaire", "stage",
               "0-2 ans", "première expérience"],
    "senior": ["senior", "lead", "principal", "staff", "expert", "5+ ans",
               "confirmé", "head of", "architecte"],
    "mid": ["mid", "intermédiaire", "3 ans", "4 ans", "2-5 ans"],
}

LANGUES_TERMS: dict[str, list[str]] = {
    "fr": ["français", "francais", "french", "francophone"],
    "en": ["anglais", "english", "fluent english", "bilingue anglais"],
    "nl": ["néerlandais", "neerlandais", "dutch", "nederlands", "flamand"],
    "de": ["allemand", "german", "deutsch"],
}

CONTRAT_TERMS: dict[str, list[str]] = {
    "cdi": ["cdi", "permanent", "temps plein", "indéterminée"],
    "cdd": ["cdd", "déterminée", "temporaire"],
    "freelance": ["freelance", "indépendant", "independant", "contractor",
                  "consultant externe"],
    "stage": ["stage", "stagiaire", "internship"],
    "alternance": ["alternance", "apprentissage", "apprenti"],
}

REMOTE_TERMS: dict[str, list[str]] = {
    "full_remote": ["full remote", "100% remote", "télétravail complet",
                    "fully remote", "remote first"],
    "hybride": ["hybride", "hybrid", "2 jours", "3 jours", "télétravail partiel",
                "remote partiel"],
    "sur_site": ["sur site", "on-site", "on site", "présentiel", "no remote"],
}

PART_IA_FORTE = ["llm", "genai", "machine learning", "deep learning", "modèle",
                 "ia générative", "rag", "fine-tuning", "nlp", "computer vision"]
PART_IA_MOYENNE = ["data", "automatisation", "ml", "intelligence artificielle",
                   "analytics", "prédictif"]


def detect_categorie(texte: str, table: dict[str, list[str]], defaut: str) -> str:
    """Renvoie la catégorie dont les mots-clés apparaissent le plus."""
    bas = texte.lower()
    meilleur, score_max = defaut, 0
    for cat, mots in table.items():
        score = sum(bas.count(m) for m in mots)
        if score > score_max:
            meilleur, score_max = cat, score
    return meilleur
