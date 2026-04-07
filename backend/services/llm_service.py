"""
services/llm_service.py  [OPTIONAL — SAFE TO DELETE]
-----------------------------------------------------
Uses Gemini 1.5 Flash to turn structured rule data into a
human-friendly natural language explanation.

This file is NEVER imported at the top level anywhere.
It is only loaded dynamically by response_service.py
when USE_LLM=true is set in .env.

The LLM is ONLY used to explain — it never makes decisions.
All logic (which rule applies, what the charges are) happens
in core/ before this file is ever called.
"""

import json
import requests

from config import config


def _build_prompt(data: dict, query: str, ddg_context: str | None) -> str:
    print("STEP 2: Building prompt...")

    try:
        charges_summary = json.dumps(data, indent=2, default=str)
    except Exception as e:
        print("PROMPT ERROR:", e)
        charges_summary = str(data)

    extra_context = ""
    if ddg_context:
        extra_context = f"""
Additional context from web:
{ddg_context}
"""

    print("STEP 2: Prompt built")

    return f"""You are a helpful flight cancellation assistant.

User asked: "{query}"

Here is the airline policy data:
{charges_summary}
{extra_context}
Explain the cancellation charges clearly and simply.
Use ₹ symbol where needed.
Do NOT add extra rules or invent charges.
Keep it short, friendly, and clear.
"""


def explain_charges(data: dict, query: str, ddg_context: str | None = None) -> str:
    print("LLM FUNCTION CALLED 🚀")

    if not config.GEMMA_API_KEY:
        raise RuntimeError(
            "GEMMA_API_KEY is not set in .env. "
            "Either set the key or disable USE_LLM."
        )

    print("STEP 1: Starting LLM")
    prompt = _build_prompt(data, query, ddg_context)
    print("STEP 1: Prompt ready")

    payload = {
        "contents": [
            {
                "parts": [{"text": prompt}]
            }
        ]
    }

    # Always use v1beta — v1 does NOT support gemini-1.5-flash
    api_url = config.GEMMA_API_URL
    if "/v1/models/" in api_url and "/v1beta/" not in api_url:
        print("⚠️  WARNING: Auto-correcting /v1/ → /v1beta/ in URL")
        api_url = api_url.replace("/v1/models/", "/v1beta/models/")

    url = f"{api_url}?key={config.GEMMA_API_KEY}"
    print("STEP 3: Making API call to:", api_url)

    try:
        response = requests.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=15,
        )
    except requests.RequestException as e:
        print("REQUEST ERROR:", e)
        raise RuntimeError(f"Network error calling Gemini API: {e}") from e

    print("STATUS:", response.status_code)

    if response.status_code != 200:
        print("RESPONSE:", response.text[:300])
        raise RuntimeError(
            f"Gemini API returned {response.status_code}: {response.text[:200]}"
        )

    result = response.json()

    try:
        return result["candidates"][0]["content"]["parts"][0]["text"].strip()
    except (KeyError, IndexError) as exc:
        raise RuntimeError(f"Unexpected Gemini response format: {exc}") from exc