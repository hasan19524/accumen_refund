"""
services/duckduckgo_service.py  [OPTIONAL — SAFE TO DELETE]
-----------------------------------------------------------
Uses the DuckDuckGo Instant Answer API to fetch a short
abstract about an airline or policy topic.
 
This is an OPTIONAL helper — it is never called by core logic.
You can use it in llm_service.py or views.py to enrich the
response with publicly available information.
 
Safe to delete: nothing in the core pipeline imports this.
"""
 
import requests
from config import config
 
 
def search_info(query: str) -> str | None:
    """
    Search DuckDuckGo and return the AbstractText from the result.
 
    Parameters
    ----------
    query : Search query string (e.g. "IndiGo cancellation policy GULF").
 
    Returns
    -------
    str  — AbstractText if available.
    None — if no abstract was found or the request failed.
    """
    try:
        response = requests.get(
            config.DUCKDUCKGO_API_URL,
            params={
                "q":      query,
                "format": "json",
                "no_html": "1",
                "skip_disambig": "1",
            },
            timeout=5,
        )
 
        if response.status_code != 200:
            return None
 
        data = response.json()
        abstract = data.get("AbstractText", "").strip()
        return abstract or None
 
    except requests.RequestException:
        return None
 