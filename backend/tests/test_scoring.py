from app.models import DIMENSIONS, OffreExtraite, Profil
from app.pipeline.scoring import scorer
from app.db import new_offre_id

CV = (
    "Développeur full-stack JavaScript React Next.js Node TypeScript. "
    "Explorations LLM Ollama. PostgreSQL Docker Python. Français anglais. "
    "Bruxelles."
)


def _profil():
    return Profil(id=new_offre_id(), cv_texte=CV,
                  preferences={"contrat": "cdi", "lieux": ["Bruxelles"],
                               "langues": ["fr", "en"], "seniorite": "mid"})


def test_scoring_toutes_dimensions_presentes():
    offre = OffreExtraite(stack=["python", "react"], seniorite="mid",
                          langues_requises=["fr"], type_contrat="cdi",
                          lieu="Bruxelles", remote="hybride",
                          part_ia_estimee="forte")
    sc = scorer(offre, _profil())
    assert set(sc.scores) == set(DIMENSIONS)
    assert 0 <= sc.score_global <= 100


def test_langue_manquante_explique():
    offre = OffreExtraite(langues_requises=["nl"], part_ia_estimee="forte")
    sc = scorer(offre, _profil())
    assert sc.scores["langue"] == "partiel"
    assert "néerlandais" in sc.explications["langue"].lower()


def test_seniorite_trop_haute_faible():
    offre = OffreExtraite(seniorite="senior", part_ia_estimee="forte")
    sc = scorer(offre, _profil())
    assert sc.scores["seniorite"] in {"partiel", "faible"}
    assert "seniorite" in sc.explications


def test_bonne_offre_score_eleve():
    offre = OffreExtraite(stack=["python", "react", "docker"], seniorite="mid",
                          langues_requises=["fr", "en"], type_contrat="cdi",
                          lieu="Bruxelles", remote="hybride",
                          part_ia_estimee="forte")
    sc = scorer(offre, _profil())
    assert sc.score_global >= 80
