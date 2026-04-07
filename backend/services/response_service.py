"""
services/response_service.py
-----------------------------
Decides HOW to respond based on the USE_LLM flag.

  use_llm = False → return structured JSON payload directly
  use_llm = True  → fetch DuckDuckGo context, then ask Gemini LLM
"""

import importlib


def _structured_response(data: dict) -> dict:
    return {
        "type": "data",
        "payload": {
            "airline":      data.get("airline"),
            "destination":  data.get("destination"),
            "region":       data.get("region"),
            "rule_type":    data.get("rule_type"),
            "charges":      data.get("charges"),
            "fare_options": data.get("fare_options"),
        },
    }


def _fetch_ddg_context(query: str) -> str | None:
    try:
        duckduckgo_service = importlib.import_module("services.duckduckgo_service")
        result = duckduckgo_service.search_info(query)
        if result:
            print(f"DDG context found: {result[:80]}...")
        else:
            print("DDG: no abstract found for this query")
        return result
    except Exception as e:
        print(f"DDG fetch failed (non-critical): {e}")
        return None


def generate_response(data: dict, query: str, use_llm: bool) -> dict:
    print("USE_LLM VALUE:", use_llm)

    if not use_llm:
        return _structured_response(data)

    # Step 1: DuckDuckGo enrichment
    ddg_context = _fetch_ddg_context(
        f"{data.get('airline', '')} cancellation policy {data.get('region', '')}"
    )

    # Step 2: Dynamic LLM import
    try:
        print("Trying to import LLM...")
        llm_service = importlib.import_module("services.llm_service")
        print("LLM imported successfully")
    except ModuleNotFoundError:
        return _structured_response(data)

    # Step 3: Call LLM
    try:
        message = llm_service.explain_charges(
            data=data,
            query=query,
            ddg_context=ddg_context,
        )
        return {"type": "text", "message": message}
    except Exception as exc:
        print(f"LLM call failed: {exc}")
        return {
            "type": "error",
            "message": f"LLM unavailable ({exc}). Returning structured data instead.",
            "payload": _structured_response(data)["payload"],
        }