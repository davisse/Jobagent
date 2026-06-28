"""Brique 4 — Scoring offre vs CV : 6 dimensions + explication NL.

La valeur ajoutée du projet : pas juste un chiffre, un diagnostic en langage
naturel sur les segments faibles (spec §3 brique 4).
"""

from __future__ import annotations

from ..llm import LLMUnavailable, chat_json, ollama_available
from ..models import DIMENSIONS, OffreExtraite, Profil, Scoring
from . import taxonomie as tx

# Poids des dimensions dans le score global (somme = 100).
POIDS: dict[str, int] = {
    "stack": 30,
    "part_ia": 25,
    "seniorite": 15,
    "langue": 15,
    "lieu": 10,
    "contrat": 5,
}

_VALEUR = {"fort": 1.0, "partiel": 0.5, "faible": 0.0}
_RANG_SENIOR = {"junior": 1, "mid": 2, "senior": 3}

_SYSTEM = (
    "Tu es un conseiller emploi. Tu compares une offre à un CV et réponds "
    "UNIQUEMENT par un JSON valide."
)

_PROMPT_TMPL = """\
Compare l'offre au CV et note chaque dimension par 'fort', 'partiel' ou 'faible'.
Pour chaque dimension non 'fort', donne une explication courte (1 phrase, en
français). Dimensions : stack, seniorite, langue, contrat, lieu, part_ia.

Réponds avec ce JSON :
{{"scores": {{"stack": "...", "seniorite": "...", "langue": "...",
"contrat": "...", "lieu": "...", "part_ia": "..."}},
"explications": {{"<dimension>": "<phrase>"}}}}

CV :
\"\"\"{cv}\"\"\"

Offre :
\"\"\"{offre}\"\"\"
"""


def scorer(offre: OffreExtraite, profil: Profil) -> Scoring:
    if ollama_available():
        try:
            data = chat_json(
                _PROMPT_TMPL.format(cv=profil.cv_texte[:4000],
                                    offre=offre.model_dump_json()),
                system=_SYSTEM,
            )
            sc = _depuis_llm(data)
            if sc is not None:
                return sc
        except LLMUnavailable:
            pass
    return _heuristique(offre, profil)


def _depuis_llm(data: dict) -> Scoring | None:
    scores_in = data.get("scores")
    if not isinstance(scores_in, dict):
        return None
    scores: dict[str, str] = {}
    for dim in DIMENSIONS:
        val = str(scores_in.get(dim, "partiel")).strip().lower()
        scores[dim] = val if val in _VALEUR else "partiel"
    expl_in = data.get("explications") or {}
    explications = {k: str(v) for k, v in expl_in.items()
                    if isinstance(expl_in, dict) and v}
    return Scoring(score_global=_global(scores), scores=scores,  # type: ignore[arg-type]
                   explications=explications)


def _heuristique(offre: OffreExtraite, profil: Profil) -> Scoring:
    cv = profil.cv_texte.lower()
    prefs = profil.preferences or {}
    scores: dict[str, str] = {}
    explications: dict[str, str] = {}

    # --- stack : recouvrement offre <-> CV ---
    cv_stack = {t for t in tx.STACK_TERMS if t in cv}
    offre_stack = {s.lower() for s in offre.stack}
    if offre_stack:
        communs = offre_stack & cv_stack
        ratio = len(communs) / len(offre_stack)
        if ratio >= 0.6:
            scores["stack"] = "fort"
        elif ratio >= 0.25:
            scores["stack"] = "partiel"
            manquants = ", ".join(sorted(offre_stack - cv_stack)[:3])
            explications["stack"] = f"Stack partiellement couverte ; à renforcer : {manquants}."
        else:
            scores["stack"] = "faible"
            manquants = ", ".join(sorted(offre_stack - cv_stack)[:3])
            explications["stack"] = f"Stack éloignée du CV ({manquants})."
    else:
        scores["stack"] = "partiel"
        explications["stack"] = "Stack de l'offre non précisée."

    # --- séniorité ---
    cv_sen = prefs.get("seniorite") or tx.detect_categorie(cv, tx.SENIORITE_TERMS, "mid")
    off_sen = offre.seniorite or "mid"
    delta = _RANG_SENIOR.get(off_sen, 2) - _RANG_SENIOR.get(cv_sen, 2)
    if delta <= 0:
        scores["seniorite"] = "fort"
    elif delta == 1:
        scores["seniorite"] = "partiel"
        explications["seniorite"] = f"Offre {off_sen} légèrement au-dessus de ton niveau ({cv_sen})."
    else:
        scores["seniorite"] = "faible"
        explications["seniorite"] = f"Offre {off_sen} bien au-dessus de ton niveau ({cv_sen})."

    # --- langues : chaque langue requise doit être maîtrisée ---
    langues_ok = set(prefs.get("langues") or [])
    for lang, mots in tx.LANGUES_TERMS.items():
        if any(m in cv for m in mots):
            langues_ok.add(lang)
    requises = set(offre.langues_requises)
    manquantes = requises - langues_ok
    if not requises or not manquantes:
        scores["langue"] = "fort"
    elif len(manquantes) == 1:
        scores["langue"] = "partiel"
        explications["langue"] = f"{_nom_langue(next(iter(manquantes)))} requis."
    else:
        scores["langue"] = "faible"
        noms = ", ".join(_nom_langue(l) for l in sorted(manquantes))
        explications["langue"] = f"Langues requises non maîtrisées : {noms}."

    # --- contrat ---
    contrat_pref = prefs.get("contrat") or "cdi"
    if not offre.type_contrat or offre.type_contrat == contrat_pref:
        scores["contrat"] = "fort"
    else:
        scores["contrat"] = "partiel"
        explications["contrat"] = f"Contrat {offre.type_contrat} (tu vises {contrat_pref})."

    # --- lieu / remote ---
    lieux_ok = [l.lower() for l in (prefs.get("lieux") or [])]
    remote_ok = offre.remote in ("full_remote", "hybride")
    if remote_ok or not offre.lieu:
        scores["lieu"] = "fort"
    elif not lieux_ok or any(l in offre.lieu.lower() for l in lieux_ok):
        scores["lieu"] = "fort"
    else:
        scores["lieu"] = "partiel"
        explications["lieu"] = f"Lieu {offre.lieu} hors de tes zones et sur site."

    # --- part IA réelle ---
    cv_ia = any(m in cv for m in tx.PART_IA_FORTE + tx.PART_IA_MOYENNE)
    part = offre.part_ia_estimee or "faible"
    if part == "forte":
        scores["part_ia"] = "fort"
    elif part == "moyenne":
        scores["part_ia"] = "partiel" if cv_ia else "partiel"
        explications["part_ia"] = "Part IA moyenne : poste mixte, pas 100% IA."
    else:
        scores["part_ia"] = "faible"
        explications["part_ia"] = "Peu ou pas d'IA réelle dans l'offre."

    return Scoring(score_global=_global(scores), scores=scores,  # type: ignore[arg-type]
                   explications=explications)


def _global(scores: dict[str, str]) -> int:
    total = 0.0
    for dim, poids in POIDS.items():
        total += poids * _VALEUR.get(scores.get(dim, "partiel"), 0.5)
    return round(total)


def _nom_langue(code: str) -> str:
    return {"fr": "français", "en": "anglais", "nl": "néerlandais",
            "de": "allemand"}.get(code, code)
