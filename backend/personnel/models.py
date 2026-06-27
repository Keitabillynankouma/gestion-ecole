"""Enseignants et personnel administratif de l'école."""
from django.conf import settings
from django.db import models


class Enseignant(models.Model):
    """Un enseignant. Peut être relié à un compte de connexion (Utilisateur)."""

    class Sexe(models.TextChoices):
        MASCULIN = "M", "Masculin"
        FEMININ = "F", "Féminin"

    class Statut(models.TextChoices):
        PERMANENT = "PERMANENT", "Permanent"
        VACATAIRE = "VACATAIRE", "Vacataire"
        CONTRACTUEL = "CONTRACTUEL", "Contractuel"

    matricule = models.CharField("Matricule", max_length=30, unique=True)
    nom = models.CharField("Nom", max_length=100)
    prenom = models.CharField("Prénom(s)", max_length=120)
    sexe = models.CharField("Sexe", max_length=1, choices=Sexe.choices)
    telephone = models.CharField("Téléphone", max_length=40, blank=True)
    email = models.EmailField("Email", blank=True)
    specialite = models.CharField("Spécialité / matière principale", max_length=120, blank=True)
    statut = models.CharField("Statut", max_length=20, choices=Statut.choices, default=Statut.PERMANENT)
    date_embauche = models.DateField("Date d'embauche", null=True, blank=True)

    # Matières que l'enseignant dispense : limite ce qu'il peut noter/évaluer.
    matieres = models.ManyToManyField(
        "notes.Matiere", blank=True, related_name="enseignants",
        verbose_name="Matières dispensées",
    )

    # Lien facultatif vers un compte de connexion
    utilisateur = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="profil_enseignant",
    )

    class Meta:
        verbose_name = "Enseignant"
        verbose_name_plural = "Enseignants"
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.prenom}"

    @property
    def nom_complet(self):
        return f"{self.nom} {self.prenom}"


class PersonnelAdministratif(models.Model):
    """Personnel non enseignant : secrétariat, comptabilité, surveillance, etc."""
    matricule = models.CharField("Matricule", max_length=30, unique=True)
    nom = models.CharField("Nom", max_length=100)
    prenom = models.CharField("Prénom(s)", max_length=120)
    fonction = models.CharField("Fonction", max_length=120)
    telephone = models.CharField("Téléphone", max_length=40, blank=True)
    date_embauche = models.DateField("Date d'embauche", null=True, blank=True)

    class Meta:
        verbose_name = "Personnel administratif"
        verbose_name_plural = "Personnel administratif"
        ordering = ["nom", "prenom"]

    def __str__(self):
        return f"{self.nom} {self.prenom} — {self.fonction}"
