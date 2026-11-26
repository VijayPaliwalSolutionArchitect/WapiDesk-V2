"""Application settings loaded from environment / .env via pydantic-settings."""

from __future__ import annotations

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Runtime configuration for WapiDesk V2."""

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Core ---
    app_name: str = "WapiDesk V2 — WhatsApp Customer Support Hub"
    app_version: str = "2.0.0"
    debug: bool = False
    port: int = 8094

    # --- Persistence ---
    database_url: str = str(BACKEND_DIR / "data" / "wapidesk.db")

    # --- WhatsApp Cloud API (Meta BSP) ---
    whatsapp_verify_token: str = "wapidesk_meta_verify_token_v2"
    whatsapp_webhook_secret: str = ""
    whatsapp_cloud_api_token: str = ""
    whatsapp_phone_number_id: str = "109876543210987"

    # --- 24-Hour Customer Messaging Window ---
    enforce_24h_window: bool = True
    session_timeout_hours: int = 24

    # --- Handoff & Governance ---
    knowledge_max_sources: int = 3
    qa_confidence_threshold: float = 0.4
    default_hours: str = "09:00-18:00"


settings = Settings()
