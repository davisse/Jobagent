from app.models import OffreBrute
from app.pipeline.extraction import extraire

OFFRE_IA = (
    "Software Developer · solutions IA chez Yuma. Stack open source, full stack, "
    "architecture. Python, LLM, RAG. CDI, hybride, Louvain-la-Neuve / Bruxelles. "
    "Français et anglais. Séniorité mid."
)


def test_extraction_secteur_et_type():
    o = extraire(OffreBrute(source="manuel", texte_brut=OFFRE_IA))
    assert o.secteur == "conseil_ia"
    assert o.type_poste == "ia_pure"
    assert o.part_ia_estimee == "forte"


def test_extraction_stack_et_langues():
    o = extraire(OffreBrute(source="manuel", texte_brut=OFFRE_IA))
    assert "python" in o.stack
    assert set(o.langues_requises) >= {"fr", "en"}
    assert o.type_contrat == "cdi"
    assert o.remote == "hybride"


def test_extraction_hints_prioritaires():
    o = extraire(OffreBrute(source="adzuna", texte_brut="texte",
                            titre_hint="Mon Titre", entreprise_hint="ACME",
                            lieu_hint="Gand"))
    assert o.titre == "Mon Titre"
    assert o.entreprise == "ACME"
    assert o.lieu == "Gand"


def test_extraction_neerlandais_detecte():
    o = extraire(OffreBrute(source="manuel",
                            texte_brut="Data engineer, néerlandais requis, Spark."))
    assert "nl" in o.langues_requises
    assert o.type_poste == "data"
