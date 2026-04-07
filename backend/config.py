"""
config.py
---------
Single source of truth for all environment variables.
Lives at backend/config.py — .env is in the same backend/ folder.
"""
 
import os
from pathlib import Path
from dotenv import load_dotenv
 
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
 
 
class Config:
    # ── Django ─────────────────────────────────────────────────────
    SECRET_KEY: str = os.getenv("DJANGO_SECRET_KEY", "insecure-default-key")
    DEBUG: bool = os.getenv("DJANGO_DEBUG", "true").lower() == "true"
    ALLOWED_HOSTS: list[str] = os.getenv(
        "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1"
    ).split(",")
 
    # ── Feature flags ───────────────────────────────────────────────
    USE_LLM: bool = os.getenv("USE_LLM", "false").lower() == "true"
    USE_UI: bool = os.getenv("USE_UI", "false").lower() == "true"
 
    # ── Data source flag ────────────────────────────────────────────
    # false = rules.json (default, works now)
    # true  = Amadeus API (set this only at integration time)
    USE_LIVE_DATA: bool = os.getenv("USE_LIVE_DATA", "false").lower() == "true"
 
    # ── Security ────────────────────────────────────────────────────
    BACKEND_API_KEY: str = os.getenv("BACKEND_API_KEY", "")
 
    # ── Gemini LLM ──────────────────────────────────────────────────
    GEMMA_API_KEY: str = os.getenv("GEMMA_API_KEY", "")
    GEMMA_API_URL: str = os.getenv(
        "GEMMA_API_URL",
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent",
    )
 
    # ── Amadeus (future) ────────────────────────────────────────────
    # Leave blank until integration time
    AMADEUS_API_KEY: str = os.getenv("AMADEUS_API_KEY", "")
    AMADEUS_API_SECRET: str = os.getenv("AMADEUS_API_SECRET", "")
 
    # ── Data ────────────────────────────────────────────────────────
    RULES_JSON_PATH: Path = BASE_DIR / "data" / "rules.json"
 
 
config = Config()
 