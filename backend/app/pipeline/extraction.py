"""Brique 2 — Extraction LLM : offre brute -> JSON normalisé.

Tente Qwen via Ollama (prompt contraint à du JSON) ; en cas d'indisponibilité,
repli sur une extraction heuristique par mots-clés (déterministe).
"""

from __future__ import annotations

import re

from ..llm import LLMUnavailable, chat_json, ollama_available
from ..models import OffreBrute, OffreExtraite
from . import taxonomie as tx

_SYSTEM = (
    "Tu es un extracteur d'offres d'emploi. Tu réponds UNIQUEMENT par un objet "
    "JSON valide, sans texte autour, sans markdown."
)

_PROMPT_TMPL = """\
Analyse l'offre d'emploi ci-dessous et renvoie un JSON avec EXACTEMENT ces clés :
- titre (string)
- entreprise (string)
- secteur : un de [conseil_ia, fintech, esn, energie, sante, startup, defaut]
- type_poste : un de [ia_pure, data, consulting, fullstack, embarque, defaut]
- stack (array de technologies)
- seniorite : un de [junior, mid, senior]
- langues_requises (array parmi [fr, en, nl, de])
- type_contrat : un de [cdi, cdd, freelance, stage, alternance]
- lieu (string)
- remote : un de [full_remote, hybride, sur_site]
- part_ia_estimee : un de [forte, moyenne, faible]

Offre :
\"\"\"
{texte}
\"\"\"
"""


def extraire(offre: OffreBrute) -> OffreExtraite:
    if ollama_available():
        try:
            data = chat_json(_PROMPT_TMPL.format(texte=offre.texte_brut[:6000]),
                             system=_SYSTEM)
            if data:
                return _depuis_llm(data, offre)
        except LLMUnavailable:
            pass
    return _heuristique(offre)


def _depuis_llm(data: dict, offre: OffreBrute) -> OffreExtraite:
    """Normalise / valide la sortie LLM, complétée par les hints de la source."""
    def _liste(v) -> list[str]:
        if isinstance(v, list):
            return [str(x).strip() for x in v if str(x).strip()]
        if isinstance(v, str) and v.strip():
            return [s.strip() for s in re.split(r"[,;/]", v) if s.strip()]
        return []

    return OffreExtraite(
        titre=str(data.get("titre") or offre.titre_hint or "").strip(),
        entreprise=str(data.get("entreprise") or offre.entreprise_hint or "").strip(),
        secteur=str(data.get("secteur") or "defaut").strip() or "defaut",
        type_poste=str(data.get("type_poste") or "defaut").strip() or "defaut",
        stack=_liste(data.get("stack")),
        seniorite=str(data.get("seniorite") or "").strip(),
        langues_requises=_liste(data.get("langues_requises")),
        type_contrat=str(data.get("type_contrat") or "").strip(),
        lieu=str(data.get("lieu") or offre.lieu_hint or "").strip(),
        remote=str(data.get("remote") or "").strip(),
        part_ia_estimee=str(data.get("part_ia_estimee") or "").strip(),
    )


def _heuristique(offre: OffreBrute) -> OffreExtraite:
    texte = offre.texte_brut
    bas = texte.lower()

    return OffreExtraite(
        titre=offre.titre_hint or _devine_titre(texte),
        entreprise=offre.entreprise_hint or _devine_entreprise(texte),
        secteur=tx.detect_categorie(texte, tx.SECTEURS, "defaut"),
        type_poste=tx.detect_categorie(texte, tx.TYPES_POSTE, "defaut"),
        stack=sorted({t for t in tx.STACK_TERMS if t in bas}),
        seniorite=tx.detect_categorie(texte, tx.SENIORITE_TERMS, "mid"),
        langues_requises=sorted(
            {lang for lang, mots in tx.LANGUES_TERMS.items()
             if any(m in bas for m in mots)}
        ),
        type_contrat=tx.detect_categorie(texte, tx.CONTRAT_TERMS, "cdi"),
        lieu=offre.lieu_hint or _devine_lieu(texte),
        remote=tx.detect_categorie(texte, tx.REMOTE_TERMS, "sur_site"),
        part_ia_estimee=_part_ia(bas),
    )


def _part_ia(bas: str) -> str:
    if any(m in bas for m in tx.PART_IA_FORTE):
        return "forte"
    if any(m in bas for m in tx.PART_IA_MOYENNE):
        return "moyenne"
    return "faible"


def _devine_titre(texte: str) -> str:
    for ligne in texte.splitlines():
        ligne = ligne.strip()
        if ligne:
            return ligne[:120]
    return ""


def _devine_entreprise(texte: str) -> str:
    # Capture 1 à 3 mots capitalisés après « chez / at / entreprise: », sans
    # franchir une ponctuation de fin de phrase.
    m = re.search(
        r"(?:chez|at|entreprise[ :]+|company[ :]+)\s*"
        r"([A-ZÉ][\w&\-]+(?:\s+[A-ZÉ][\w&\-]+){0,2})",
        texte,
    )
    return m.group(1).strip() if m else ""


_LIEUX_CONNUS = ["Bruxelles", "Brussels", "Louvain-la-Neuve", "Liège", "Gand",
                 "Anvers", "Namur", "Charleroi", "Wavre", "Belgique", "Paris",
                 "Lyon", "Luxembourg", "Remote"]


def _devine_lieu(texte: str) -> str:
    for lieu in _LIEUX_CONNUS:
        if lieu.lower() in texte.lower():
            return lieu
    return ""
