"""Configuration centralisée, chargée depuis l'environnement (.env)."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de données — vide => repli en mémoire.
    database_url: str = ""

    # Ollama — vide => repli heuristique.
    ollama_base_url: str = "http://localhost:11434"
    ollama_chat_model: str = "qwen2.5:7b"
    ollama_embed_model: str = "nomic-embed-text"
    embed_dim: int = 768

    # Adzuna — vide => source désactivée.
    adzuna_app_id: str = ""
    adzuna_app_key: str = ""
    adzuna_country: str = "be"

    backend_cors_origins: str = "http://localhost:3000"

    @property
    def cors_origins(self) -> list[str]:
        return [o.strip() for o in self.backend_cors_origins.split(",") if o.strip()]

    @property
    def use_db(self) -> bool:
        return bool(self.database_url)

    @property
    def use_ollama(self) -> bool:
        return bool(self.ollama_base_url)

    @property
    def adzuna_enabled(self) -> bool:
        return bool(self.adzuna_app_id and self.adzuna_app_key)


settings = Settings()
