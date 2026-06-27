"""
Frais de scolarité et paiements.

Montants en Francs guinéens (GNF). Modes de paiement adaptés à la Guinée :
espèces, Orange Money, MTN Mobile Money, virement bancaire.
"""
from django.db import models
from django.db.models import Sum

from eleves.models import AnneeScolaire, Niveau, Eleve
from personnel.models import Enseignant, PersonnelAdministratif


class FraisScolarite(models.Model):
    """
    Montant attendu pour un type de frais, pour un niveau et une année.
    Ex. « Frais de scolarité — 1er trimestre » = 500 000 GNF pour la 6ème.
    """
    libelle = models.CharField("Libellé", max_length=150)
    niveau = models.ForeignKey(Niveau, on_delete=models.CASCADE, related_name="frais")
    annee = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name="frais")
    montant = models.DecimalField("Montant attendu (GNF)", max_digits=12, decimal_places=0)

    class Meta:
        verbose_name = "Frais de scolarité"
        verbose_name_plural = "Frais de scolarité"
        ordering = ["niveau", "libelle"]

    def __str__(self):
        return f"{self.libelle} — {self.niveau} ({self.montant:,.0f} GNF)"


class Paiement(models.Model):
    """Un versement effectué par (ou pour) un élève."""

    class Mode(models.TextChoices):
        ESPECES = "ESPECES", "Espèces"
        ORANGE_MONEY = "ORANGE_MONEY", "Orange Money"
        MTN_MONEY = "MTN_MONEY", "MTN Mobile Money"
        VIREMENT = "VIREMENT", "Virement bancaire"

    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name="paiements")
    frais = models.ForeignKey(
        FraisScolarite, on_delete=models.SET_NULL, null=True, blank=True, related_name="paiements"
    )
    montant = models.DecimalField("Montant versé (GNF)", max_digits=12, decimal_places=0)
    mode = models.CharField("Mode de paiement", max_length=20, choices=Mode.choices, default=Mode.ESPECES)
    reference = models.CharField("Référence / N° de transaction", max_length=80, blank=True)
    date_paiement = models.DateField("Date du paiement", auto_now_add=True)
    recu_par = models.CharField("Reçu par", max_length=120, blank=True)

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ["-date_paiement"]

    def __str__(self):
        return f"{self.eleve.nom_complet} : {self.montant:,.0f} GNF ({self.get_mode_display()})"

    @staticmethod
    def total_paye(eleve_id, frais_id=None):
        qs = Paiement.objects.filter(eleve_id=eleve_id)
        if frais_id:
            qs = qs.filter(frais_id=frais_id)
        return qs.aggregate(total=Sum("montant"))["total"] or 0


class PaiementSalaire(models.Model):
    """
    Versement d'un salaire à un membre du personnel (enseignant ou administratif).
    Montant en Francs guinéens (GNF).
    """

    class Mode(models.TextChoices):
        ESPECES = "ESPECES", "Espèces"
        ORANGE_MONEY = "ORANGE_MONEY", "Orange Money"
        MTN_MONEY = "MTN_MONEY", "MTN Mobile Money"
        VIREMENT = "VIREMENT", "Virement bancaire"

    enseignant = models.ForeignKey(
        Enseignant, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="salaires", verbose_name="Enseignant",
    )
    administratif = models.ForeignKey(
        PersonnelAdministratif, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="salaires", verbose_name="Personnel administratif",
    )
    montant = models.DecimalField("Montant (GNF)", max_digits=12, decimal_places=0)
    periode = models.CharField("Période (ex. Juin 2026)", max_length=40)
    mode = models.CharField("Mode de paiement", max_length=20, choices=Mode.choices, default=Mode.ESPECES)
    reference = models.CharField("Référence / N° de transaction", max_length=80, blank=True)
    date_paiement = models.DateField("Date du paiement", auto_now_add=True)
    recu_par = models.CharField("Payé par", max_length=120, blank=True)

    class Meta:
        verbose_name = "Paiement de salaire"
        verbose_name_plural = "Paiements de salaires"
        ordering = ["-date_paiement"]

    def __str__(self):
        return f"{self.nom_beneficiaire} : {self.montant:,.0f} GNF ({self.periode})"

    @property
    def nom_beneficiaire(self):
        if self.enseignant:
            return self.enseignant.nom_complet
        if self.administratif:
            return f"{self.administratif.nom} {self.administratif.prenom}"
        return "—"
