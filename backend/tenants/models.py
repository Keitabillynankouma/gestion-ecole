"""
Modèles du schéma PUBLIC : la liste des écoles et leurs sous-domaines.

Chaque « Ecole » correspond à un schéma PostgreSQL isolé. Quand on crée une
école, django-tenants crée automatiquement son schéma et y recopie toutes les
tables des TENANT_APPS.
"""
from django.db import models
from django_tenants.models import TenantMixin, DomainMixin


class Ecole(TenantMixin):
    """Une école cliente. Hérite de TenantMixin (champ `schema_name`)."""

    nom = models.CharField("Nom de l'école", max_length=255)
    sigle = models.CharField("Sigle", max_length=50, blank=True)

    # Coordonnées (contexte Guinée)
    ville = models.CharField("Ville", max_length=120, default="Conakry")
    commune = models.CharField("Commune / Préfecture", max_length=120, blank=True)
    adresse = models.CharField("Adresse", max_length=255, blank=True)
    telephone = models.CharField("Téléphone", max_length=40, blank=True)
    email = models.EmailField("Email", blank=True)

    # Identité visuelle
    logo = models.ImageField("Logo", upload_to="logos/", blank=True, null=True)

    # Suivi de l'abonnement
    date_creation = models.DateField("Date de création", auto_now_add=True)
    active = models.BooleanField("Active", default=True)

    # django-tenants crée automatiquement le schéma à l'enregistrement
    auto_create_schema = True

    class Meta:
        verbose_name = "École"
        verbose_name_plural = "Écoles"

    def __str__(self):
        return self.nom


class Domain(DomainMixin):
    """Sous-domaine associé à une école, ex. « ecole1.localhost »."""
    pass
