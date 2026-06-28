-- Schéma JobHunter (spec §6). Idempotent.
CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS offres (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  source        text NOT NULL,          -- 'adzuna' | 'manuel'
  url           text,
  texte_brut    text NOT NULL,
  -- champs normalisés extraits par le LLM
  titre         text,
  entreprise    text,
  secteur       text,
  type_poste    text,
  stack         text[],
  seniorite     text,
  langues       text[],
  type_contrat  text,
  lieu          text,
  remote        text,
  part_ia       text,
  -- scoring
  score_global  int,
  scores        jsonb,                  -- {stack:'fort', langue:'faible', ...}
  explications  jsonb,
  -- recherche sémantique
  embedding     vector(768),
  cree_le       timestamptz DEFAULT now()
);

CREATE TABLE IF NOT EXISTS profil (
  id            uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  cv_texte      text NOT NULL,
  preferences   jsonb,
  embedding     vector(768),
  cree_le       timestamptz DEFAULT now()
);

-- Index ANN pour la recherche cosinus (spec §6).
CREATE INDEX IF NOT EXISTS offres_embedding_idx
  ON offres USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
