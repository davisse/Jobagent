"""Orchestration du pipeline d'ingestion (relie les 4 briques)."""

from __future__ import annotations

from .db import get_store, new_offre_id
from .embeddings import embed
from .models import OffreBrute, OffreEnrichie, Profil, RechercheResultat
from .pipeline.extraction import extraire
from .pipeline.scoring import scorer
from .sources.base import Source


def _texte_embeddable(o: OffreEnrichie) -> str:
    """Concatène les champs porteurs de sens pour l'embedding de l'offre."""
    return " ".join(filter(None, [
        o.titre, o.entreprise, o.secteur, o.type_poste,
        " ".join(o.stack), o.seniorite, o.lieu, o.part_ia, o.texte_brut,
    ]))


def ingerer_offre(brute: OffreBrute) -> OffreEnrichie:
    """Brute -> extraction -> scoring (si profil) -> embedding -> stockage."""
    store = get_store()
    extraite = extraire(brute)

    offre = OffreEnrichie(
        id=new_offre_id(),
        source=brute.source,
        url=brute.url,
        texte_brut=brute.texte_brut,
        titre=extraite.titre,
        entreprise=extraite.entreprise,
        secteur=extraite.secteur,
        type_poste=extraite.type_poste,
        stack=extraite.stack,
        seniorite=extraite.seniorite,
        langues=extraite.langues_requises,
        type_contrat=extraite.type_contrat,
        lieu=extraite.lieu,
        remote=extraite.remote,
        part_ia=extraite.part_ia_estimee,
    )

    profil = store.get_profil()
    if profil is not None:
        sc = scorer(extraite, profil)
        offre.score_global = sc.score_global
        offre.scores = sc.scores
        offre.explications = sc.explications

    store.add_offre(offre, embed(_texte_embeddable(offre)))
    return offre


def ingerer_source(source: Source) -> list[OffreEnrichie]:
    return [ingerer_offre(b) for b in source.fetch()]


def enregistrer_profil(profil: Profil) -> Profil:
    """Sauve le profil puis (re)score toutes les offres déjà ingérées."""
    store = get_store()
    store.save_profil(profil, embed(profil.cv_texte))
    _rescorer_tout(profil)
    return profil


def _rescorer_tout(profil: Profil) -> None:
    from .models import OffreExtraite

    store = get_store()
    for offre in store.list_offres(limite=10_000):
        extraite = OffreExtraite(
            titre=offre.titre, entreprise=offre.entreprise, secteur=offre.secteur,
            type_poste=offre.type_poste, stack=offre.stack,
            seniorite=offre.seniorite, langues_requises=offre.langues,
            type_contrat=offre.type_contrat, lieu=offre.lieu, remote=offre.remote,
            part_ia_estimee=offre.part_ia,
        )
        sc = scorer(extraite, profil)
        offre.score_global = sc.score_global
        offre.scores = sc.scores
        offre.explications = sc.explications
        store.add_offre(offre, embed(_texte_embeddable(offre)))


def rechercher(requete: str, limite: int) -> list[RechercheResultat]:
    """Brique 3 — requête NL -> embedding -> recherche cosinus."""
    return get_store().search(embed(requete), limite)
