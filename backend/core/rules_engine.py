"""
core/rules_engine.py
--------------------
Converts destination → region, then finds the correct
cancellation rule(s) from rules.json.
 
Rule types:
  "route" — one rule per airline + region (IndiGo, SpiceJet, etc.)
  "fare"  — multiple rules per airline + region, one per fare class (Air India)
 
This module has zero knowledge of LLMs, HTTP, or Django.
It only reads rules.json and returns structured Python dicts.
"""
 
import json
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
 
 
def _resolve_region(destination: str, mapping: dict) -> Optional[str]:
    """Case-insensitive lookup of destination → region."""
    dest_lower = destination.lower()
    for key, region in mapping.items():
        if key.lower() == dest_lower:
            return region
    return None
 
 
def _match_route(rules: list, airline: str, region: str) -> Optional[dict]:
    """Find the single route-type rule for airline + region."""
    al = airline.lower()
    rg = region.upper()
    for rule in rules:
        if (
            rule["type"] == "route"
            and rule["airline"].lower() == al
            and rule["region"].upper() == rg
        ):
            return rule
    return None
 
 
def _match_fare(rules: list, airline: str, region: str) -> list[dict]:
    """Find all fare-type rules for airline + region."""
    al = airline.lower()
    rg = region.upper()
    return [
        rule for rule in rules
        if (
            rule["type"] == "fare"
            and rule["airline"].lower() == al
            and rule["region"].upper() == rg
        )
    ]
 
 
def _format_charges(charges: dict) -> list[dict]:
    """
    Convert the raw charges dict into a list of labeled entries.
 
    Input:  { "4_24_hours": 9000, "24_72_hours": 6500 }
    Output: [
        { "window": "Within 4–24 hours", "amount": 9000, "currency": "INR" },
        { "window": "Within 24–72 hours", "amount": 6500, "currency": "INR" },
    ]
    """
    label_map = {
        "4_24_hours":    "Within 4–24 hours before departure",
        "24_72_hours":   "Within 24–72 hours before departure",
        "72_plus_hours": "More than 72 hours before departure",
        "before_3_days": "More than 3 days before departure",
        "within_3_days": "Within 3 days before departure",
        "fixed":         "Flat fee (any time)",
    }
    return [
        {
            "window": label_map.get(key, key),
            "amount": amount,
            "currency": "INR",
        }
        for key, amount in charges.items()
    ]
 
 
# ──────────────────────────────────────────────────────────────────
# Public API
# ──────────────────────────────────────────────────────────────────
 
def find_rule(airline: str, destination: str) -> dict:
    """
    Find the cancellation rule(s) for the given airline and destination.
 
    Parameters
    ----------
    airline     : Airline name (from intent_parser).
    destination : Destination city/country (from intent_parser).
 
    Returns
    -------
    On success:
    {
        "airline":     "IndiGo",
        "destination": "Dubai",
        "region":      "GULF",
        "rule_type":   "route",           # or "fare"
        "charges":     [...],             # for route rules
        "fare_options": [...],            # for fare rules (list of fare variants)
        "error":       None,
    }
 
    On failure:
    {
        "error": "human-readable message"
    }
    """
    try:
        data = _load_data()
    except FileNotFoundError as exc:
        return {"error": str(exc)}
 
    # ── Step 1: resolve region ─────────────────────────────────────
    region = _resolve_region(destination, data["mapping"])
    if not region:
        supported = ", ".join(sorted(data["mapping"].keys()))
        return {
            "error": (
                f"Destination '{destination}' is not in our system. "
                f"Supported destinations: {supported}."
            )
        }
 
    rules = data["rules"]
 
    # ── Step 2: try route match ────────────────────────────────────
    route = _match_route(rules, airline, region)
    if route:
        return {
            "airline":      airline,
            "destination":  destination,
            "region":       region,
            "rule_type":    "route",
            "charges":      _format_charges(route.get("charges", {})),
            "fare_options": None,
            "error":        None,
        }
 
    # ── Step 3: try fare match ─────────────────────────────────────
    fares = _match_fare(rules, airline, region)
    if fares:
        fare_options = [
            {
                "fare_type": f.get("fare_type", "Unknown"),
                "charges":   _format_charges(f.get("charges", {})),
            }
            for f in fares
        ]
        return {
            "airline":      airline,
            "destination":  destination,
            "region":       region,
            "rule_type":    "fare",
            "charges":      None,
            "fare_options": fare_options,
            "error":        None,
        }
 
    # ── Step 4: no match ───────────────────────────────────────────
    return {
        "error": (
            f"No cancellation policy found for '{airline}' flying to the "
            f"{region} region. Please contact support."
        )
    }
 