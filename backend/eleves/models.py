"""
Élèves, classes et inscriptions.

Adapté au système éducatif guinéen : cycles Primaire / Collège / Lycée,
année scolaire de septembre à juin, inscription par année.
"""
from django.db import models


class AnneeScolaire(models.Model):
    """Ex. « 2025-2026 ». Une seule année est « active » à la fois."""
    libelle = models.CharField("Libellé", max_length=20, unique=True)
    date_debut = models.DateField("Date de début")
    date_fin = models.DateField("Date de fin")
    active = models.BooleanField("Année en cours", default=False)

    class Meta:
        verbose_name = "Année scolaire"
        verbose_name_plural = "Années scolaires"
        ordering = ["-date_debut"]

    def __str__(self):
        return self.libelle


class Niveau(models.Model):
    """Niveau scolaire, ex. CP1, 6ème, Terminale."""

    class Cycle(models.TextChoices):
        PRIMAIRE = "PRIMAIRE", "Primaire"
        COLLEGE = "COLLEGE", "Collège"
        LYCEE = "LYCEE", "Lycée"

    nom = models.CharField("Nom du niveau", max_length=50)
    cycle = models.CharField("Cycle", max_length=20, choices=Cycle.choices)
    ordre = models.PositiveSmallIntegerField("Ordre d'affichage", default=0)

    class Meta:
        verbose_name = "Niveau"
        verbose_name_plural = "Niveaux"
        ordering = ["ordre", "nom"]

    def __str__(self):
        return self.nom


class Classe(models.Model):
    """
    Une classe pour une année donnée. Par défaut, son nom est celui du niveau
    (ex. « 6ème ») : le niveau suffit. On peut préciser un nom (ex. « 6ème A »)
    si l'école a plusieurs classes d'un même niveau.
    """
    nom = models.CharField("Nom de la classe", max_length=60, blank=True)
    niveau = models.ForeignKey(Niveau, on_delete=models.PROTECT, related_name="classes")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name="classes")
    effectif_max = models.PositiveSmallIntegerField("Effectif maximum", default=60)
    professeur_principal = models.ForeignKey(
        "personnel.Enseignant", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="classes_principales",
    )

    class Meta:
        verbose_name = "Classe"
        verbose_name_plural = "Classes"
        unique_together = ("nom", "annee")
        ordering = ["niveau__ordre", "nom"]

    def save(self, *args, **kwargs):
        # Si aucun nom n'est fourni, on utilise le nom du niveau.
        if not self.nom and self.niveau_id:
            self.nom = self.niveau.nom
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.nom} ({self.annee})"

    @property
    def effectif_actuel(self):
        return self.inscriptions.filter(statut=Inscription.Statut.INSCRIT).count()


class Eleve(models.Model):
    """Dossier d'un élève (indépendant de l'année / de la classe)."""

    class Sexe(models.TextChoices):
        MASCULIN = "M", "Masculin"
        FEMININ = "F", "Féminin"

    matricule = models.CharField("Matricule", max_length=30, unique=True)
    nom = models.CharField("Nom", max_length=100)
    prenom = models.CharField("Prénom(s)", max_length=120)
    sexe = models.CharField("Sexe", max_length=1, choices=Sexe.choices)
    date_naissance = models.DateField("Date de naissance")
    lieu_naissance = models.CharField("Lieu de naissance", max_length=120, blank=True)
    photo = models.ImageField("Photo", upload_to="eleves/", blank=True, null=True)

    # Coordonnées du tuteur / parent
    nom_tuteur = models.CharField("Nom du tuteur / parent", max_length=150, blank=True)
    telephone_tuteur = models.CharField("Téléphone du tuteur", max_length=40, blank=True)
    adresse = models.CharField("Adresse", max_length=255, blank=True)

    date_enregistrement = models.DateField("Enregistré le", auto_now_add=True)

    class Meta:
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"

    @property
    def nom_complet(self):
        return f"{self.nom} {self.prenom}"


class Inscription(models.Model):
    """Lie un élève à une classe pour une année scolaire."""

    class Statut(models.TextChoices):
        INSCRIT = "INSCRIT", "Inscrit"
        TRANSFERE = "TRANSFERE", "Transféré"
        ABANDON = "ABANDON", "Abandon"

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="inscriptions")
    classe = models.ForeignKey(Classe, on_delete=models.PROTECT, related_name="inscriptions")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name="inscriptions")
    date_inscription = models.DateField("Date d'inscription", auto_now_add=True)
    statut = models.CharField("Statut", max_length=20, choices=Statut.choices, default=Statut.INSCRIT)

    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        unique_together = ("eleve", "annee")
        ordering = ["-date_inscription"]

    def __str__(self):
        return f"{self.eleve.nom_complet} → {self.classe.nom}"
