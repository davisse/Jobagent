"""Accès au LLM local (Ollama / Qwen).

Toutes les fonctions ont un **repli heuristique déterministe** : si Ollama n'est
pas joignable (ou non configuré), le pipeline continue de produire un résultat
plausible. Cela permet de développer / tester sans GPU et garde le projet
démontrable partout.
"""

from __future__ import annotations

import json
import re

import httpx

from .config import settings

_TIMEOUT = httpx.Timeout(120.0, connect=5.0)


def ollama_available() -> bool:
    """Ping rapide d'Ollama. False => on bascule sur le repli heuristique."""
    if not settings.use_ollama:
        return False
    try:
        r = httpx.get(f"{settings.ollama_base_url}/api/tags", timeout=3.0)
        return r.status_code == 200
    except httpx.HTTPError:
        return False


def chat_json(prompt: str, *, system: str = "") -> dict:
    """Appelle Ollama en mode `format=json` et renvoie le dict parsé.

    Lève `LLMUnavailable` si Ollama ne répond pas ; l'appelant retombe alors
    sur son heuristique.
    """
    payload = {
        "model": settings.ollama_chat_model,
        "prompt": prompt,
        "system": system,
        "stream": False,
        "format": "json",
        "options": {"temperature": 0},
    }
    try:
        r = httpx.post(
            f"{settings.ollama_base_url}/api/generate", json=payload, timeout=_TIMEOUT
        )
        r.raise_for_status()
        raw = r.json().get("response", "{}")
        return _safe_json(raw)
    except httpx.HTTPError as exc:  # pragma: no cover - dépend du réseau
        raise LLMUnavailable(str(exc)) from exc


class LLMUnavailable(RuntimeError):
    """Ollama injoignable — l'appelant doit utiliser son repli."""


def _safe_json(raw: str) -> dict:
    """Extrait le premier objet JSON d'une réponse, tolérant au bruit."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
    return {}
