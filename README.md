# JobHunter

> Outil de recherche d'emploi intelligent — récupère des offres depuis plusieurs
> sources, en extrait les informations clés via un LLM **local** (Ollama / Qwen),
> les compare à un CV, et les présente sous forme de **cartes « ADN d'offre »** +
> **vignettes génératives** par entreprise.

Projet personnel & vitrine GenAI / full-stack. Privé et local d'abord, gratuit,
sources légales (APIs publiques + collage manuel).

---

## Architecture

```
Frontend (Next.js / React)        →  barre de recherche NL, cartes ADN, vignettes
        │  HTTP / JSON
Backend IA (Python / FastAPI)     →  collecteur · extraction LLM · embeddings · scoring
        │
Stockage (PostgreSQL + pgvector)  →  offres structurées + embeddings + profil
        │
LLM local (Ollama / Qwen)         →  extraction JSON, scoring explicable, embeddings
```

Les quatre briques IA (voir `backend/app/pipeline/` et `backend/app/sources/`) :

1. **Agent collecteur** — sources branchables (`Source.fetch() -> list[OffreBrute]`).
   MVP : Adzuna (API gratuite, Belgique) + collage manuel.
2. **Extraction LLM** — offre brute → JSON normalisé contraint (Qwen via Ollama).
3. **Recherche sémantique** — embeddings (`nomic-embed-text`, 768d) + pgvector / cosinus.
4. **Scoring vs CV** — 6 dimensions (`fort`/`partiel`/`faible`) + explication NL.

Tout le pipeline **fonctionne sans Ollama** grâce à un repli heuristique
déterministe (`backend/app/llm.py`), pour pouvoir développer et tester sans GPU.

---

## Démarrage rapide

### 1. Infra (Postgres+pgvector + Ollama)

```bash
cp .env.example .env          # ajuster si besoin (clés Adzuna optionnelles)
docker compose up -d db ollama
# télécharger les modèles dans le conteneur ollama :
docker compose exec ollama ollama pull qwen2.5:7b
docker compose exec ollama ollama pull nomic-embed-text
```

> Pas de Docker / pas de GPU ? Le backend démarre quand même : il bascule sur le
> repli heuristique pour l'extraction/scoring et un embedding local déterministe.

### 2. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
# → http://localhost:8000/docs   (santé : /health)
```

Initialiser le schéma (si Postgres dispo) :

```bash
python -m app.cli init-db
```

### 3. Frontend

```bash
cd frontend
npm install
npm run dev
# → http://localhost:3000
```

---

## Flux d'utilisation

1. Coller son CV (`POST /profil`) ou via l'UI.
2. Ingérer des offres : Adzuna (`POST /offres/ingest/adzuna`) ou collage
   manuel (`POST /offres/ingest/manuel`). L'extraction LLM + embedding + scoring
   tournent automatiquement à l'ingestion.
3. Parcourir / rechercher : `GET /offres`, `POST /recherche` (requête NL → cosinus).
4. L'UI affiche chaque offre comme une bande ADN de 6 segments + vignette SVG.

---

## Tests

```bash
cd backend && pip install -r requirements-dev.txt && pytest
```

Les tests couvrent l'extraction heuristique, le scoring, la composition de
vignette et les sources — sans dépendance externe (ni Ollama ni Postgres).

---

## Jalons (voir spec §7)

| Jalon | Contenu | État |
|-------|---------|------|
| 0 | Socle Postgres+pgvector / Next.js / FastAPI / Ollama | ✅ |
| 1 | Ingestion Adzuna + collage manuel | ✅ |
| 2 | Extraction LLM → JSON normalisé | ✅ |
| 3 | Profil + scoring → cartes ADN | ✅ |
| 4 | Recherche sémantique (embeddings + pgvector) | ✅ |
| 5 | Agent orchestrateur autonome | ⏳ plus tard (volontairement) |

## Structure

```
backend/
  app/
    main.py            FastAPI + routers + lifespan
    config.py          settings (env)
    db.py              pool psycopg + repli en mémoire
    models.py          modèles Pydantic (OffreBrute, OffreEnrichie, Profil…)
    schema.sql         DDL (offres, profil, index ivfflat)
    llm.py             client Ollama + repli heuristique déterministe
    embeddings.py      embeddings (Ollama nomic-embed-text + repli déterministe)
    cli.py             init-db, demo
    sources/           base.py · adzuna.py · manuel.py
    pipeline/          extraction.py · scoring.py · search.py
    routers/           offres.py · profil.py · recherche.py
  tests/
frontend/
  app/                 layout, page, styles
  components/          DnaCard · Vignette · SearchBar
  lib/                 api.ts · vignette.ts (tables secteur/motif + SVG déterministe)
docker-compose.yml
```
