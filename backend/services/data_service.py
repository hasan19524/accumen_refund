"""
services/data_service.py
-------------------------
THE ONLY FILE THAT TOUCHES POLICY/FARE DATA.
 
Right now:  reads from rules.json via rules_engine.py
At integration: replace _get_live_data() with Amadeus API call.
                Nothing else in the codebase needs to change.
 
This is the swap point. Keep it clean.
"""
 
import importlib
from config import config
 
 
# ──────────────────────────────────────────────────────────────────
# Internal: data sources
# ──────────────────────────────────────────────────────────────────
 
def _get_static_data(airline: str, destination: str) -> dict:
    """
    Current source: rules.json via rules_engine.
    Works offline, no API key needed.
    """
    from core.rules_engine import find_rule
    return find_rule(airline=airline, destination=destination)
 
 
def _get_live_data(airline: str, destination: str) -> dict:
    """
    Future source: Amadeus API (real-time fare rules).
 
    TO INTEGRATE LATER:
    -------------------
    1. pip install amadeus
    2. Add to .env:
           AMADEUS_API_KEY=your_key
           AMADEUS_API_SECRET=your_secret
    3. Replace the body of this function with your Amadeus call.
    4. Return data in the SAME shape as _get_static_data() so
       nothing else in the codebase breaks.
 
    Expected return shape:
    {
        "airline":      str,
        "destination":  str,
        "region":       str,
        "rule_type":    "route" | "fare",
        "charges":      list[dict] | None,
        "fare_options": list[dict] | None,
        "error":        str | None,
    }
    """
    # ── Swap this block with real Amadeus logic at integration time ─
    raise NotImplementedError(
        "Live Amadeus data not integrated yet. "
        "Set USE_LIVE_DATA=false in .env to use static rules."
    )
 
 
# ──────────────────────────────────────────────────────────────────
# Public API — this is what views.py calls
# ──────────────────────────────────────────────────────────────────
 
def get_policy_data(airline: str, destination: str) -> dict:
    """
    Fetch cancellation policy data for an airline + destination.
 
    Reads USE_LIVE_DATA from config:
      false (default) → rules.json  (works now, no API key needed)
      true            → Amadeus API (set this at integration time)
 
    Parameters
    ----------
    airline     : Airline name from intent_parser.
    destination : Destination city from intent_parser.
 
    Returns
    -------
    dict with keys: airline, destination, region, rule_type,
                    charges, fare_options, error
    """
    if config.USE_LIVE_DATA:
        try:
            print("DATA: Fetching from Amadeus (live)...")
            return _get_live_data(airline, destination)
        except NotImplementedError as e:
            print(f"DATA: Live data not ready ({e}), falling back to static.")
            return _get_static_data(airline, destination)
        except Exception as e:
            print(f"DATA: Amadeus call failed ({e}), falling back to static.")
            return _get_static_data(airline, destination)
    else:
        print("DATA: Fetching from rules.json (static)...")
        return _get_static_data(airline, destination)
 