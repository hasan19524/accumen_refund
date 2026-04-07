"""
core/intent_parser.py
---------------------
Extracts airline and destination from free-text user input.
No external NLP libraries — pure Python string matching.
 
Strategy:
  - Load known airlines and destinations from rules.json at call time.
  - Sort all candidates by length (longest first) to avoid substring
    collisions — "Air India Express" is tried before "Air India".
  - Case-insensitive matching throughout.
"""
 
import json
from pathlib import Path
from typing import Optional
 
from config import config
 
 
# ──────────────────────────────────────────────────────────────────
# Internal helpers
# ──────────────────────────────────────────────────────────────────
 
def _load_data() -> dict:
    path = config.RULES_JSON_PATH
    if not path.exists():
        raise FileNotFoundError(f"rules.json not found at {path}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)
 
 
def _unique_airlines(data: dict) -> list[str]:
    """Extract unique airline names, sorted longest-first."""
    airlines = {rule["airline"] for rule in data["rules"]}
    return sorted(airlines, key=len, reverse=True)
 
 
def _unique_destinations(data: dict) -> list[str]:
    """Extract all mapping keys (cities/countries), sorted longest-first."""
    return sorted(data["mapping"].keys(), key=len, reverse=True)
 
 
def _find_match(text_lower: str, candidates: list[str]) -> Optional[str]:
    """
    Scan lowercased text for the first candidate substring match.
    Returns the original-cased candidate or None.
    """
    for candidate in candidates:
        if candidate.lower() in text_lower:
            return candidate
    return None
 
 
# ──────────────────────────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────────────────────────
 
def parse_intent(user_input: str) -> dict:
    """
    Parse raw user input and extract structured entities.
 
    Parameters
    ----------
    user_input : Free-text string from the user.
 
    Returns
    -------
    dict with keys:
        "airline"     : str | None
        "destination" : str | None
        "error"       : str | None  (set if input is invalid or entities missing)
    """
    if not user_input or not user_input.strip():
        return {"airline": None, "destination": None, "error": "Empty query."}
 
    try:
        data = _load_data()
    except FileNotFoundError as exc:
        return {"airline": None, "destination": None, "error": str(exc)}
 
    text_lower = user_input.lower()
    airlines     = _unique_airlines(data)
    destinations = _unique_destinations(data)
 
    airline     = _find_match(text_lower, airlines)
    destination = _find_match(text_lower, destinations)
 
    # ── Build error message for missing entities ───────────────────
    if not airline and not destination:
        return {
            "airline": None,
            "destination": None,
            "error": (
                "I couldn't identify an airline or destination. "
                f"Supported airlines: {', '.join(sorted(airlines))}. "
                f"Supported destinations: {', '.join(sorted(destinations))}."
            ),
        }
 
    if not airline:
        return {
            "airline": None,
            "destination": destination,
            "error": (
                f"I found the destination '{destination}' but couldn't identify an airline. "
                f"Supported airlines: {', '.join(sorted(airlines))}."
            ),
        }
 
    if not destination:
        return {
            "airline": airline,
            "destination": None,
            "error": (
                f"I found the airline '{airline}' but couldn't identify a destination. "
                f"Supported destinations: {', '.join(sorted(destinations))}."
            ),
        }
 
    return {"airline": airline, "destination": destination, "error": None}
 