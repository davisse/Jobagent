"""Couche de stockage.

Deux implémentations derrière une même interface :
- `PgStore`  : PostgreSQL + pgvector (production / spec §6).
- `MemStore` : en mémoire, pour dev/tests sans base.

`get_store()` choisit selon la présence de `DATABASE_URL`.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Protocol
from uuid import UUID, uuid4

from .config import settings
from .embeddings import cosine
from .models import OffreEnrichie, Profil, RechercheResultat

_SCHEMA_PATH = Path(__file__).with_name("schema.sql")


class Store(Protocol):
    def init_schema(self) -> None: ...
    def add_offre(self, offre: OffreEnrichie, embedding: list[float]) -> None: ...
    def get_offre(self, oid: UUID) -> OffreEnrichie | None: ...
    def list_offres(self, limite: int = 100) -> list[OffreEnrichie]: ...
    def search(self, query_emb: list[float], limite: int) -> list[RechercheResultat]: ...
    def save_profil(self, profil: Profil, embedding: list[float]) -> Profil: ...
    def get_profil(self) -> Profil | None: ...


# --------------------------------------------------------------------------- #
# Implémentation en mémoire
# --------------------------------------------------------------------------- #
class MemStore:
    def __init__(self) -> None:
        self._offres: dict[UUID, OffreEnrichie] = {}
        self._emb: dict[UUID, list[float]] = {}
        self._profil: Profil | None = None

    def init_schema(self) -> None:  # rien à faire
        return

    def add_offre(self, offre: OffreEnrichie, embedding: list[float]) -> None:
        self._offres[offre.id] = offre
        self._emb[offre.id] = embedding

    def get_offre(self, oid: UUID) -> OffreEnrichie | None:
        return self._offres.get(oid)

    def list_offres(self, limite: int = 100) -> list[OffreEnrichie]:
        offres = sorted(
            self._offres.values(),
            key=lambda o: (o.score_global, o.cree_le or 0),
            reverse=True,
        )
        return offres[:limite]

    def search(self, query_emb: list[float], limite: int) -> list[RechercheResultat]:
        scored = [
            RechercheResultat(offre=o, similarite=cosine(query_emb, self._emb[oid]))
            for oid, o in self._offres.items()
        ]
        scored.sort(key=lambda r: r.similarite, reverse=True)
        return scored[:limite]

    def save_profil(self, profil: Profil, embedding: list[float]) -> Profil:
        self._profil = profil
        return profil

    def get_profil(self) -> Profil | None:
        return self._profil


# --------------------------------------------------------------------------- #
# Implémentation PostgreSQL + pgvector
# --------------------------------------------------------------------------- #
class PgStore:
    def __init__(self, dsn: str) -> None:
        from psycopg_pool import ConnectionPool

        self.pool = ConnectionPool(dsn, min_size=1, max_size=5, open=True)

    def init_schema(self) -> None:
        ddl = _SCHEMA_PATH.read_text(encoding="utf-8")
        with self.pool.connection() as conn:
            conn.execute(ddl)

    def add_offre(self, offre: OffreEnrichie, embedding: list[float]) -> None:
        with self.pool.connection() as conn:
            conn.execute(
                """
                INSERT INTO offres
                  (id, source, url, texte_brut, titre, entreprise, secteur,
                   type_poste, stack, seniorite, langues, type_contrat, lieu,
                   remote, part_ia, score_global, scores, explications, embedding)
                VALUES
                  (%(id)s, %(source)s, %(url)s, %(texte_brut)s, %(titre)s,
                   %(entreprise)s, %(secteur)s, %(type_poste)s, %(stack)s,
                   %(seniorite)s, %(langues)s, %(type_contrat)s, %(lieu)s,
                   %(remote)s, %(part_ia)s, %(score_global)s, %(scores)s,
                   %(explications)s, %(embedding)s)
                ON CONFLICT (id) DO UPDATE SET
                  titre = EXCLUDED.titre,
                  entreprise = EXCLUDED.entreprise,
                  secteur = EXCLUDED.secteur,
                  type_poste = EXCLUDED.type_poste,
                  stack = EXCLUDED.stack,
                  seniorite = EXCLUDED.seniorite,
                  langues = EXCLUDED.langues,
                  type_contrat = EXCLUDED.type_contrat,
                  lieu = EXCLUDED.lieu,
                  remote = EXCLUDED.remote,
                  part_ia = EXCLUDED.part_ia,
                  score_global = EXCLUDED.score_global,
                  scores = EXCLUDED.scores,
                  explications = EXCLUDED.explications,
                  embedding = EXCLUDED.embedding
                """,
                {
                    "id": str(offre.id),
                    "source": offre.source,
                    "url": offre.url,
                    "texte_brut": offre.texte_brut,
                    "titre": offre.titre,
                    "entreprise": offre.entreprise,
                    "secteur": offre.secteur,
                    "type_poste": offre.type_poste,
                    "stack": offre.stack,
                    "seniorite": offre.seniorite,
                    "langues": offre.langues,
                    "type_contrat": offre.type_contrat,
                    "lieu": offre.lieu,
                    "remote": offre.remote,
                    "part_ia": offre.part_ia,
                    "score_global": offre.score_global,
                    "scores": json.dumps(offre.scores),
                    "explications": json.dumps(offre.explications),
                    "embedding": _vec(embedding),
                },
            )

    def get_offre(self, oid: UUID) -> OffreEnrichie | None:
        with self.pool.connection() as conn:
            row = conn.execute(f"SELECT {_COLS} FROM offres WHERE id = %s",
                               (str(oid),)).fetchone()
        return _row_to_offre(row) if row else None

    def list_offres(self, limite: int = 100) -> list[OffreEnrichie]:
        with self.pool.connection() as conn:
            rows = conn.execute(
                f"SELECT {_COLS} FROM offres "
                "ORDER BY score_global DESC NULLS LAST, cree_le DESC LIMIT %s",
                (limite,),
            ).fetchall()
        return [_row_to_offre(r) for r in rows]

    def search(self, query_emb: list[float], limite: int) -> list[RechercheResultat]:
        with self.pool.connection() as conn:
            rows = conn.execute(
                f"SELECT {_COLS}, 1 - (embedding <=> %s::vector) AS sim "
                "FROM offres WHERE embedding IS NOT NULL "
                "ORDER BY embedding <=> %s::vector LIMIT %s",
                (_vec(query_emb), _vec(query_emb), limite),
            ).fetchall()
        return [
            RechercheResultat(offre=_row_to_offre(r[:-1]), similarite=float(r[-1]))
            for r in rows
        ]

    def save_profil(self, profil: Profil, embedding: list[float]) -> Profil:
        with self.pool.connection() as conn:
            conn.execute(
                "INSERT INTO profil (id, cv_texte, preferences, embedding) "
                "VALUES (%s, %s, %s, %s)",
                (str(profil.id), profil.cv_texte,
                 json.dumps(profil.preferences), _vec(embedding)),
            )
        return profil

    def get_profil(self) -> Profil | None:
        with self.pool.connection() as conn:
            row = conn.execute(
                "SELECT id, cv_texte, preferences FROM profil "
                "ORDER BY cree_le DESC LIMIT 1"
            ).fetchone()
        if not row:
            return None
        return Profil(id=row[0], cv_texte=row[1], preferences=row[2] or {})


_COLS = (
    "id, source, url, texte_brut, titre, entreprise, secteur, type_poste, "
    "stack, seniorite, langues, type_contrat, lieu, remote, part_ia, "
    "score_global, scores, explications, cree_le"
)


def _vec(embedding: list[float]) -> str:
    """Formate une liste en littéral pgvector '[1,2,3]'."""
    return "[" + ",".join(f"{x:.6f}" for x in embedding) + "]"


def _row_to_offre(r) -> OffreEnrichie:
    return OffreEnrichie(
        id=r[0], source=r[1], url=r[2], texte_brut=r[3], titre=r[4] or "",
        entreprise=r[5] or "", secteur=r[6] or "defaut",
        type_poste=r[7] or "defaut", stack=r[8] or [], seniorite=r[9] or "",
        langues=r[10] or [], type_contrat=r[11] or "", lieu=r[12] or "",
        remote=r[13] or "", part_ia=r[14] or "", score_global=r[15] or 0,
        scores=r[16] or {}, explications=r[17] or {}, cree_le=r[18],
    )


# --------------------------------------------------------------------------- #
_store: Store | None = None


def get_store() -> Store:
    global _store
    if _store is None:
        _store = PgStore(settings.database_url) if settings.use_db else MemStore()
    return _store


def new_offre_id() -> UUID:
    return uuid4()
