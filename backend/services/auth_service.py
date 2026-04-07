"""
services/auth_service.py
------------------------
Validates the x-api-key header on incoming requests.
 
Usage in views.py:
    auth_error = require_api_key(request)
    if auth_error:
        return auth_error   # returns 401 JsonResponse
"""
 
from django.http import JsonResponse
 
from config import config
 
def require_api_key(request) -> JsonResponse | None:
    """
    Check that the request carries a valid x-api-key header.
 
    Returns None if the key is valid (caller may proceed).
    Returns a 401 JsonResponse if the key is missing or wrong.
 
    Edge case: if BACKEND_API_KEY is not set in .env, all requests
    are rejected to prevent accidentally running an open API.
    """
    if not config.BACKEND_API_KEY:
        return JsonResponse(
            {
                "error": "Server misconfiguration: BACKEND_API_KEY is not set. "
                "Please set it in your .env file."
            },
            status=500,
        )
 
    incoming_key = request.headers.get("x-api-key", "").strip()
 
    if not incoming_key:
        return JsonResponse(
            {"error": "Missing x-api-key header."},
            status=401,
        )
 
    if incoming_key != config.BACKEND_API_KEY:
        return JsonResponse(
            {"error": "Invalid API key."},
            status=401,
        )
 
    return None  # ← auth passed
 