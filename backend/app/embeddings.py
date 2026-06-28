"""Embeddings pour la recherche sémantique (spec §3 brique 3).

Ollama `nomic-embed-text` (768d) si disponible, sinon un embedding local
déterministe par sacs de hash (« hashing trick ») — pas aussi bon, mais
suffisant pour faire tourner et tester la recherche cosinus sans modèle.
"""

from __future__ import annotations

import hashlib
import math
import re

import httpx

from .config import settings

_TIMEOUT = httpx.Timeout(60.0, connect=5.0)
_TOKEN_RE = re.compile(r"[a-zàâäéèêëîïôöùûüç0-9]+", re.IGNORECASE)


def embed(texte: str) -> list[float]:
    """Renvoie un vecteur de dimension `settings.embed_dim`, normalisé L2."""
    vec = _embed_ollama(texte) if settings.use_ollama else None
    if vec is None:
        vec = _embed_hashing(texte, settings.embed_dim)
    return vec


def _embed_ollama(texte: str) -> list[float] | None:
    try:
        r = httpx.post(
            f"{settings.ollama_base_url}/api/embeddings",
            json={"model": settings.ollama_embed_model, "prompt": texte},
            timeout=_TIMEOUT,
        )
        r.raise_for_status()
        vec = r.json().get("embedding")
        if isinstance(vec, list) and vec:
            return _l2_normalize([float(x) for x in vec])
    except httpx.HTTPError:
        return None
    return None


def _embed_hashing(texte: str, dim: int) -> list[float]:
    """Embedding déterministe : chaque token incrémente un bucket signé."""
    vec = [0.0] * dim
    for tok in _TOKEN_RE.findall(texte.lower()):
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        idx = h % dim
        sign = 1.0 if (h >> 8) & 1 else -1.0
        vec[idx] += sign
    return _l2_normalize(vec)


def _l2_normalize(vec: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in vec))
    if norm == 0:
        return vec
    return [x / norm for x in vec]


def cosine(a: list[float], b: list[float]) -> float:
    """Similarité cosinus (vecteurs supposés de même dimension)."""
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(x * x for x in b))
    if na == 0 or nb == 0:
        return 0.0
    return dot / (na * nb)
