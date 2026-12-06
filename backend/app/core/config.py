"""
Application Configuration & Environment Settings for ResolveIQ AI.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PROJECT_ROOT = BASE_DIR.parent

class Settings:
    PROJECT_NAME: str = "ResolveIQ AI"
    OFFICIAL_TITLE: str = (
        "Design and Development of an Intelligent IT Service Desk and Enterprise "
        "Knowledge Management System Using Natural Language Processing, Machine Learning and Artificial Intelligence"
    )
    TAGLINE: str = "Understand Issues. Resolve Faster. Work Smarter."
    VERSION: str = "2.4.0-enterprise"
    API_V1_STR: str = "/api/v1"

    SECRET_KEY: str = os.getenv("RESOLVEIQ_SECRET_KEY", "resolveiq-local-dev-secret-key-change-in-prod-98f2a1c4e7b6")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "480"))

    DATABASE_URL: str = os.getenv("DATABASE_URL", f"sqlite:///{BASE_DIR / 'resolveiq.db'}")
    SQLITE_PATH: Path = Path(os.getenv("RESOLVEIQ_SQLITE_PATH", str(BASE_DIR / "resolveiq.db")))

    ML_ARTIFACTS_DIR: Path = PROJECT_ROOT / "ml" / "artifacts"
    ML_DATASETS_DIR: Path = PROJECT_ROOT / "ml" / "datasets"
    KB_DOCS_DIR: Path = PROJECT_ROOT / "knowledge_base" / "documents"
    KB_PROCESSED_DIR: Path = PROJECT_ROOT / "knowledge_base" / "processed"
    UPLOADS_DIR: Path = PROJECT_ROOT / "storage" / "uploads"
    REPORTS_DIR: Path = PROJECT_ROOT / "storage" / "reports"

    MAX_UPLOAD_SIZE_BYTES: int = 10 * 1024 * 1024
    ALLOWED_EXTENSIONS: set = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg", ".log", ".csv"}
    AUTH_RATE_LIMIT_ATTEMPTS: int = int(os.getenv("AUTH_RATE_LIMIT_ATTEMPTS", "20"))
    AUTH_RATE_LIMIT_WINDOW_SECONDS: int = int(os.getenv("AUTH_RATE_LIMIT_WINDOW_SECONDS", "60"))

    CORS_ORIGINS: list = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8000",
        "http://127.0.0.1:8000",
    ]

settings = Settings()
for _dir in [
    settings.ML_ARTIFACTS_DIR, settings.ML_DATASETS_DIR,
    settings.KB_DOCS_DIR, settings.KB_PROCESSED_DIR,
    settings.UPLOADS_DIR, settings.REPORTS_DIR,
]:
    _dir.mkdir(parents=True, exist_ok=True)
