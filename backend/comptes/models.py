"""
Utilisateur personnalisé propre à chaque école.

Comme cette app est dans TENANT_APPS, la table des utilisateurs est isolée :
les comptes d'une école ne sont jamais visibles par une autre.
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class Utilisateur(AbstractUser):
    """Compte de connexion. Le rôle détermine les droits dans l'application."""

    class Role(models.TextChoices):
        DIRECTION = "DIRECTION", "Direction"
        SECRETARIAT = "SECRETARIAT", "Secrétariat"
        ENSEIGNANT = "ENSEIGNANT", "Enseignant"
        COMPTABLE = "COMPTABLE", "Comptable"

    role = models.CharField(
        "Rôle", max_length=20, choices=Role.choices, default=Role.SECRETARIAT
    )
    telephone = models.CharField("Téléphone", max_length=40, blank=True)

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"

    def __str__(self):
        nom_complet = self.get_full_name()
        return nom_complet or self.username
