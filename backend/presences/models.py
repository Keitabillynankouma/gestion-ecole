"""Suivi quotidien des présences et absences des élèves."""
from django.db import models

from eleves.models import Eleve, Classe


class Presence(models.Model):
    """État de présence d'un élève pour une date donnée."""

    class Statut(models.TextChoices):
        PRESENT = "PRESENT", "Présent"
        ABSENT = "ABSENT", "Absent"
        RETARD = "RETARD", "Retard"

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="presences")
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="presences")
    date = models.DateField("Date")
    statut = models.CharField("Statut", max_length=10, choices=Statut.choices, default=Statut.PRESENT)
    justifie = models.BooleanField("Absence justifiée", default=False)
    motif = models.CharField("Motif", max_length=200, blank=True)

    class Meta:
        verbose_name = "Présence"
        verbose_name_plural = "Présences"
        unique_together = ("eleve", "date")
        ordering = ["-date"]

    def __str__(self):
        return f"{self.eleve.nom_complet} — {self.date} : {self.get_statut_display()}"
