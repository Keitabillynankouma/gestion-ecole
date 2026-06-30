"""
Matières, trimestres, évaluations et notes.

Barème guinéen : notes sur 20, moyenne pondérée par le coefficient de chaque
matière, organisation en trois trimestres.
"""
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models

from eleves.models import AnneeScolaire, Classe, Eleve
from personnel.models import Enseignant


class Matiere(models.Model):
    """Une matière enseignée, avec son coefficient par défaut."""
    nom = models.CharField("Nom", max_length=120)
    code = models.CharField("Code", max_length=20, blank=True)
    coefficient = models.PositiveSmallIntegerField("Coefficient", default=1)

    class Meta:
        verbose_name = "Matière"
        verbose_name_plural = "Matières"
        ordering = ["nom"]

    def __str__(self):
        return self.nom


class ClasseMatiere(models.Model):
    """
    Coefficient d'une matière pour une classe donnée.

    Le coefficient peut varier selon la classe (ex. Maths coef 4 en Terminale,
    coef 2 en 6e). S'il n'existe pas de ligne pour une (classe, matière), on
    retombe sur le coefficient par défaut de la matière.
    """
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="coefficients")
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name="coefficients_classe")
    coefficient = models.PositiveSmallIntegerField("Coefficient", default=1)

    class Meta:
        verbose_name = "Coefficient par classe"
        verbose_name_plural = "Coefficients par classe"
        unique_together = ("classe", "matiere")

    def __str__(self):
        return f"{self.matiere} — {self.classe.nom} : coef {self.coefficient}"


class Trimestre(models.Model):
    """Un des trois trimestres d'une année scolaire."""
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name="trimestres")
    numero = models.PositiveSmallIntegerField("Numéro (1, 2 ou 3)")
    date_debut = models.DateField("Date de début", null=True, blank=True)
    date_fin = models.DateField("Date de fin", null=True, blank=True)

    class Meta:
        verbose_name = "Trimestre"
        verbose_name_plural = "Trimestres"
        unique_together = ("annee", "numero")
        ordering = ["annee", "numero"]

    def __str__(self):
        return f"Trimestre {self.numero} — {self.annee}"


class Evaluation(models.Model):
    """Une évaluation donnée dans une classe pour une matière et un trimestre."""

    class Type(models.TextChoices):
        INTERROGATION = "INTERRO", "Interrogation"
        DEVOIR = "DEVOIR", "Devoir"
        COMPOSITION = "COMPO", "Composition"

    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name="evaluations")
    matiere = models.ForeignKey(Matiere, on_delete=models.PROTECT, related_name="evaluations")
    trimestre = models.ForeignKey(Trimestre, on_delete=models.CASCADE, related_name="evaluations")
    enseignant = models.ForeignKey(
        Enseignant, on_delete=models.SET_NULL, null=True, blank=True, related_name="evaluations"
    )
    type = models.CharField("Type", max_length=10, choices=Type.choices, default=Type.DEVOIR)
    titre = models.CharField("Titre / intitulé", max_length=150, blank=True)
    bareme = models.DecimalField("Barème", max_digits=5, decimal_places=2, default=20)
    date = models.DateField("Date", null=True, blank=True)

    class Meta:
        verbose_name = "Évaluation"
        verbose_name_plural = "Évaluations"
        ordering = ["-date"]

    def __str__(self):
        return f"{self.get_type_display()} {self.matiere} — {self.classe.nom}"


class Note(models.Model):
    """Note d'un élève à une évaluation (sur le barème de l'évaluation)."""
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE, related_name="notes")
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="notes")
    valeur = models.DecimalField(
        "Note", max_digits=5, decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(20)],
    )
    observation = models.CharField("Observation", max_length=120, blank=True)

    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        unique_together = ("evaluation", "eleve")

    def __str__(self):
        return f"{self.eleve.nom_complet} : {self.valeur}/{self.evaluation.bareme}"

    @property
    def valeur_sur_20(self):
        """Ramène la note sur 20 quel que soit le barème."""
        if self.evaluation.bareme:
            return round(float(self.valeur) * 20 / float(self.evaluation.bareme), 2)
        return float(self.valeur)
