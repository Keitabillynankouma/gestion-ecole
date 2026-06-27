"""
URLs du schéma PUBLIC (partagé).

Ce schéma sert à gérer la liste des écoles (les « tenants »).
C'est ici qu'on crée / liste les écoles, depuis le sous-domaine principal.
"""
from django.urls import path, include

urlpatterns = [
    path("api/", include("tenants.urls")),
]
