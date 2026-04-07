"""
chat/urls.py
------------
URL routes for the chat app.
"""
 
from django.urls import path
from . import views
 
urlpatterns = [
    path("chat/", views.chat_view, name="chat"),
    path("health/", views.health, name="health"),
]
 