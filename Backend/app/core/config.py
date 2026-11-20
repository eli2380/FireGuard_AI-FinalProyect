
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DB_FILE = BACKEND_DIR / "fireguard_dev.db"
DEFAULT_DB_URL = f"sqlite:///{DEFAULT_DB_FILE.as_posix()}"


class Settings(BaseSettings):

    PROJECT_NAME: str = "FIREGUARD AI"
    PROJECT_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"

    DATABASE_URL: str = DEFAULT_DB_URL

    # Configuración de Gemini API para el Bot RAG con rotación de modelos
    GEMINI_API_KEY: str | None = None
    GEMINI_API_KEYS: list[str] = []
    # Lista priorizada de modelos para fallback cuando se agotan tokens o cuota
    GEMINI_MODELS: list[str] = [
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-3.8-flash",
        "gemini-flash-lite-latest",
        "gemma-4-26b-a4b-it",
    ]

    # Modelo para Gemini Live API (interacción en tiempo real por WebSocket)
    GEMINI_LIVE_MODEL: str = "gemini-3.8-live"

    # Configuración de CORS para integración con Frontend (Next.js / Vite / React)
    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "*"
    ]

    model_config = SettingsConfigDict(
        env_file=(str(BACKEND_DIR / ".env"), ".env"),
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
