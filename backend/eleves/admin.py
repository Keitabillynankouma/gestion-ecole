from django.contrib import admin

from .models import AnneeScolaire, Niveau, Classe, Eleve, Inscription


@admin.register(AnneeScolaire)
class AnneeScolaireAdmin(admin.ModelAdmin):
    list_display = ("libelle", "date_debut", "date_fin", "active")
    list_filter = ("active",)


@admin.register(Niveau)
class NiveauAdmin(admin.ModelAdmin):
    list_display = ("nom", "cycle", "ordre")
    list_filter = ("cycle",)


@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ("nom", "niveau", "annee", "effectif_max")
    list_filter = ("annee", "niveau")


@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "sexe", "date_naissance")
    search_fields = ("matricule", "nom", "prenom")
    list_filter = ("sexe",)


@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ("eleve", "classe", "annee", "statut", "date_inscription")
    list_filter = ("annee", "classe", "statut")
