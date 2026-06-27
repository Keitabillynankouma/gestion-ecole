from django.contrib import admin

from .models import Enseignant, PersonnelAdministratif


@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "specialite", "statut")
    search_fields = ("matricule", "nom", "prenom")
    list_filter = ("statut", "sexe")


@admin.register(PersonnelAdministratif)
class PersonnelAdministratifAdmin(admin.ModelAdmin):
    list_display = ("matricule", "nom", "prenom", "fonction")
    search_fields = ("matricule", "nom", "prenom", "fonction")
