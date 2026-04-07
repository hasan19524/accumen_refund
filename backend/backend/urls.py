
"""
backend/urls.py
---------------
Root URL router.
All chat API routes are namespaced under /api/.
"""
 
from django.urls import path, include
 
urlpatterns = [
    path("api/", include("chat.urls")),
]
 