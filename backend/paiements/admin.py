from django.contrib import admin

from .models import FraisScolarite, Paiement


@admin.register(FraisScolarite)
class FraisScolariteAdmin(admin.ModelAdmin):
    list_display = ("libelle", "niveau", "annee", "montant")
    list_filter = ("annee", "niveau")


@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ("eleve", "montant", "mode", "date_paiement", "reference")
    list_filter = ("mode", "date_paiement")
    search_fields = ("eleve__nom", "eleve__prenom", "reference")
