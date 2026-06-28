"""Force le mode 100% local (pas d'Ollama, pas de Postgres) pour les tests."""

import pytest

from app import db
from app.config import settings


@pytest.fixture(autouse=True)
def local_mode():
    settings.ollama_base_url = ""   # => repli heuristique + embedding par hash
    settings.database_url = ""      # => MemStore
    db._store = None                # réinitialise le store mémoire entre tests
    yield
    db._store = None
