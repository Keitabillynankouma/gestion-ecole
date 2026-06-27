from django.contrib import admin

from .models import Matiere, Trimestre, Evaluation, Note


@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ("nom", "code", "coefficient")


@admin.register(Trimestre)
class TrimestreAdmin(admin.ModelAdmin):
    list_display = ("numero", "annee", "date_debut", "date_fin")
    list_filter = ("annee",)


@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ("titre", "type", "matiere", "classe", "trimestre", "date")
    list_filter = ("type", "trimestre", "classe")


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ("eleve", "evaluation", "valeur")
    search_fields = ("eleve__nom", "eleve__prenom")
