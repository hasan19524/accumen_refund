"""
chat/views.py
-------------
Deliberately thin. The view does exactly three things:
  1. Authenticate the request
  2. Call core/service functions
  3. Return a JsonResponse
 
No business logic lives here. If you find yourself writing
if/else about airlines or charges inside this file, move it
to core/ instead.
"""
 
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
 
from services.auth_service import require_api_key
from core.intent_parser import parse_intent
from services.data_service import get_policy_data        # ← was rules_engine
from services.response_service import generate_response
from config import config
 
 
@csrf_exempt
@require_http_methods(["POST"])
def chat_view(request):
    """
    POST /api/chat/
 
    Headers:
        x-api-key: <BACKEND_API_KEY>
 
    Body:
        { "query": "Can I cancel my IndiGo flight to Dubai?" }
 
    Response (LLM disabled):
        { "type": "data", "payload": { "airline": "IndiGo", ... } }
 
    Response (LLM enabled):
        { "type": "text", "message": "Here are the charges..." }
    """
 
    # ── 1. Authenticate ────────────────────────────────────────────
    auth_error = require_api_key(request)
    if auth_error:
        return auth_error
 
    # ── 2. Parse body ──────────────────────────────────────────────
    try:
        body = json.loads(request.body)
        query = body.get("query", "").strip()
    except (json.JSONDecodeError, AttributeError):
        return JsonResponse(
            {"error": "Invalid JSON body. Send: {\"query\": \"...\"}"},
            status=400,
        )
 
    if not query:
        return JsonResponse(
            {"error": "The 'query' field is required and cannot be empty."},
            status=400,
        )
 
    # ── 3. Parse intent ────────────────────────────────────────────
    parsed = parse_intent(query)
 
    if parsed.get("error"):
        return JsonResponse({"error": parsed["error"]}, status=422)
 
    # ── 4. Fetch policy data (static now → Amadeus at integration) ─
    policy_data = get_policy_data(
        airline=parsed["airline"],
        destination=parsed["destination"],
    )
 
    if policy_data.get("error"):
        return JsonResponse({"error": policy_data["error"]}, status=404)
 
    # ── 5. Generate response (LLM or structured) ───────────────────
    response_data = generate_response(
        data=policy_data,
        query=query,
        use_llm=config.USE_LLM,
    )
 
    return JsonResponse(response_data, status=200)
 
 
@require_http_methods(["GET"])
def health(request):
    """
    GET /api/health/
 
    Quick liveness check — no auth required.
    Returns current feature flag states so you can verify config.
    """
    return JsonResponse(
        {
            "status":        "ok",
            "use_llm":       config.USE_LLM,
            "use_ui":        config.USE_UI,
            "use_live_data": config.USE_LIVE_DATA,   # ← new flag
        }
    )
 