from app.embeddings import cosine, embed
from app.models import OffreBrute, Profil
from app.db import new_offre_id, get_store
from app.service import enregistrer_profil, ingerer_offre, rechercher
from app.sources.manuel import ManuelSource


def test_ingestion_complete_et_scoring():
    enregistrer_profil(Profil(
        id=new_offre_id(),
        cv_texte="Full-stack JS React Node Python Ollama LLM. Français anglais.",
        preferences={"langues": ["fr", "en"]},
    ))
    offre = ingerer_offre(OffreBrute(
        source="manuel",
        texte_brut="AI Engineer, Python LLM RAG, CDI hybride Bruxelles, français.",
    ))
    assert offre.id in {o.id for o in get_store().list_offres()}
    assert offre.score_global > 0
    assert offre.scores  # scoré car profil présent


def test_recherche_semantique_pertinence():
    ingerer_offre(OffreBrute(source="manuel",
                             texte_brut="Embedded C++ firmware RTOS énergie Liège"))
    ia = ingerer_offre(OffreBrute(
        source="manuel",
        texte_brut="AI Engineer LLM RAG GenAI Python produit Bruxelles"))
    res = rechercher("poste IA orienté produit avec LLM", limite=5)
    assert res
    assert res[0].offre.id == ia.id  # l'offre IA remonte en tête


def test_embedding_dimension_et_norme():
    v = embed("python react llm")
    assert len(v) == 768
    assert abs(cosine(v, v) - 1.0) < 1e-6


def test_manuel_source_vide():
    assert ManuelSource(texte="  ").fetch() == []
