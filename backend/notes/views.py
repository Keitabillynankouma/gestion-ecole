from collections import defaultdict
from io import BytesIO

from django.http import HttpResponse
from rest_framework import viewsets
from rest_framework.views import APIView
from rest_framework.response import Response

from comptes.models import Utilisateur
from comptes.permissions import role_permission, SECRETARIAT, ENSEIGNANT
from eleves.models import Eleve
from .models import Matiere, Trimestre, Evaluation, Note, ClasseMatiere
from .serializers import (
    MatiereSerializer, TrimestreSerializer, EvaluationSerializer, NoteSerializer,
)

EcritureSecretariat = role_permission(lecture=None, ecriture={SECRETARIAT})
EcritureEnseignant = role_permission(lecture=None, ecriture={ENSEIGNANT})
EcritureEnseignantOuSecretariat = role_permission(lecture=None, ecriture={ENSEIGNANT, SECRETARIAT})


def _profil_enseignant(user):
    """Renvoie le profil Enseignant lié au compte, ou None."""
    return getattr(user, "profil_enseignant", None)


def _est_enseignant(user):
    return not user.is_superuser and user.role == Utilisateur.Role.ENSEIGNANT


def calculer_bulletin(eleve, trimestre_id):
    """Calcule le bulletin (moyennes par matière + moyenne générale)."""
    notes = (
        Note.objects
        .filter(eleve=eleve, evaluation__trimestre_id=trimestre_id)
        .select_related("evaluation__matiere", "evaluation__classe")
    )
    par_matiere = defaultdict(list)
    infos = {}  # matiere_id -> (nom, classe_id, coefficient_defaut)
    for note in notes:
        ev = note.evaluation
        matiere = ev.matiere
        par_matiere[matiere.id].append(note.valeur_sur_20)
        infos[matiere.id] = (matiere.nom, ev.classe_id, matiere.coefficient)

    # Coefficients propres aux classes concernées (une seule requête).
    overrides = {}
    classes_ids = {classe_id for (_, classe_id, _) in infos.values()}
    if classes_ids:
        for cm in ClasseMatiere.objects.filter(classe_id__in=classes_ids):
            overrides[(cm.classe_id, cm.matiere_id)] = cm.coefficient

    lignes = []
    total_points = 0
    total_coeffs = 0
    for matiere_id, valeurs in par_matiere.items():
        nom, classe_id, coeff_defaut = infos[matiere_id]
        # Coefficient de la classe s'il existe, sinon le coefficient par défaut.
        coeff = overrides.get((classe_id, matiere_id), coeff_defaut)
        moyenne = round(sum(valeurs) / len(valeurs), 2)
        lignes.append({
            "matiere": nom, "coefficient": coeff, "moyenne": moyenne,
            "points": round(moyenne * coeff, 2), "nb_notes": len(valeurs),
        })
        total_points += moyenne * coeff
        total_coeffs += coeff

    moyenne_generale = round(total_points / total_coeffs, 2) if total_coeffs else None
    return lignes, moyenne_generale


class MatiereViewSet(viewsets.ModelViewSet):
    queryset = Matiere.objects.all()
    serializer_class = MatiereSerializer
    permission_classes = [EcritureSecretariat]


class CoefficientsClasseView(APIView):
    """
    Coefficients des matières pour une classe donnée.

    GET ?classe=<id> : renvoie toutes les matières avec leur coefficient
        effectif pour cette classe (le coefficient propre à la classe s'il
        existe, sinon le coefficient par défaut de la matière).
    POST {classe, lignes:[{matiere, coefficient}, ...]} : enregistre en masse.
    """
    permission_classes = [EcritureSecretariat]

    def get(self, request):
        classe_id = request.query_params.get("classe")
        if not classe_id:
            return Response({"detail": "Paramètre 'classe' requis."}, status=400)
        overrides = {
            cm.matiere_id: cm.coefficient
            for cm in ClasseMatiere.objects.filter(classe_id=classe_id)
        }
        lignes = [
            {
                "matiere": m.id,
                "matiere_nom": m.nom,
                "coefficient": overrides.get(m.id, m.coefficient),
                "personnalise": m.id in overrides,
            }
            for m in Matiere.objects.all()
        ]
        return Response({"classe": int(classe_id), "lignes": lignes})

    def post(self, request):
        classe_id = request.data.get("classe")
        lignes = request.data.get("lignes", [])
        if not classe_id:
            return Response({"detail": "Paramètre 'classe' requis."}, status=400)
        enregistrees = 0
        for ligne in lignes:
            matiere_id = ligne.get("matiere")
            coefficient = ligne.get("coefficient")
            if matiere_id is None or coefficient in (None, ""):
                continue
            ClasseMatiere.objects.update_or_create(
                classe_id=classe_id,
                matiere_id=matiere_id,
                defaults={"coefficient": int(coefficient)},
            )
            enregistrees += 1
        return Response({"detail": "Coefficients enregistrés.", "enregistrees": enregistrees})


class TrimestreViewSet(viewsets.ModelViewSet):
    queryset = Trimestre.objects.select_related("annee").all()
    serializer_class = TrimestreSerializer
    permission_classes = [EcritureSecretariat]


class EvaluationViewSet(viewsets.ModelViewSet):
    queryset = Evaluation.objects.select_related("classe", "matiere", "trimestre").all()
    serializer_class = EvaluationSerializer
    permission_classes = [EcritureEnseignantOuSecretariat]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        # Un enseignant ne voit que les évaluations de SES matières dispensées
        if _est_enseignant(user):
            profil = _profil_enseignant(user)
            qs = qs.filter(matiere__in=profil.matieres.all()) if profil else qs.none()
        classe = self.request.query_params.get("classe")
        trimestre = self.request.query_params.get("trimestre")
        if classe:
            qs = qs.filter(classe_id=classe)
        if trimestre:
            qs = qs.filter(trimestre_id=trimestre)
        return qs

    def _verifier_matiere(self, serializer):
        """Empêche un enseignant de créer/modifier une évaluation hors de ses matières."""
        from rest_framework.exceptions import PermissionDenied
        user = self.request.user
        if not _est_enseignant(user):
            serializer.save()
            return
        profil = _profil_enseignant(user)
        matiere = serializer.validated_data.get("matiere")
        if not profil or (matiere and matiere not in profil.matieres.all()):
            raise PermissionDenied("Vous ne dispensez pas cette matière.")
        # On rattache l'évaluation à l'enseignant connecté
        serializer.save(enseignant=profil)

    def perform_create(self, serializer):
        self._verifier_matiere(serializer)

    def perform_update(self, serializer):
        self._verifier_matiere(serializer)


class NoteViewSet(viewsets.ModelViewSet):
    queryset = Note.objects.select_related("eleve", "evaluation").all()
    serializer_class = NoteSerializer
    permission_classes = [EcritureEnseignant]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        if _est_enseignant(user):
            profil = _profil_enseignant(user)
            qs = qs.filter(evaluation__matiere__in=profil.matieres.all()) if profil else qs.none()
        evaluation = self.request.query_params.get("evaluation")
        if evaluation:
            qs = qs.filter(evaluation_id=evaluation)
        return qs

    def _verifier(self, serializer):
        from rest_framework.exceptions import PermissionDenied
        user = self.request.user
        if _est_enseignant(user):
            profil = _profil_enseignant(user)
            evaluation = serializer.validated_data.get("evaluation")
            matieres = profil.matieres.all() if profil else []
            if not profil or (evaluation and evaluation.matiere not in matieres):
                raise PermissionDenied("Vous ne pouvez noter que vos propres matières.")
        serializer.save()

    def perform_create(self, serializer):
        self._verifier(serializer)

    def perform_update(self, serializer):
        self._verifier(serializer)


class NotesBulkView(APIView):
    """
    Saisie en masse des notes d'une évaluation.
    Corps : { "evaluation": <id>, "notes": [ {"eleve": id, "valeur": x, "observation": ""}, ... ] }
    Crée ou met à jour chaque note.
    """
    permission_classes = [EcritureEnseignant]

    def post(self, request):
        evaluation_id = request.data.get("evaluation")
        notes = request.data.get("notes", [])
        if not evaluation_id:
            return Response({"detail": "Champ « evaluation » requis."}, status=400)
        try:
            evaluation = Evaluation.objects.get(pk=evaluation_id)
        except Evaluation.DoesNotExist:
            return Response({"detail": "Évaluation introuvable."}, status=404)

        # Un enseignant ne peut saisir que dans ses matières dispensées
        if _est_enseignant(request.user):
            profil = _profil_enseignant(request.user)
            if not profil or evaluation.matiere not in profil.matieres.all():
                return Response(
                    {"detail": "Vous ne pouvez noter que vos propres matières."}, status=403)

        enregistrees = 0
        for item in notes:
            eleve_id = item.get("eleve")
            valeur = item.get("valeur")
            if eleve_id is None or valeur in (None, ""):
                continue
            Note.objects.update_or_create(
                evaluation=evaluation, eleve_id=eleve_id,
                defaults={"valeur": valeur, "observation": item.get("observation", "")},
            )
            enregistrees += 1
        return Response({"enregistrees": enregistrees})


class BulletinView(APIView):
    """Bulletin (JSON) d'un élève pour un trimestre. ?eleve=<id>&trimestre=<id>"""

    def get(self, request):
        eleve_id = request.query_params.get("eleve")
        trimestre_id = request.query_params.get("trimestre")
        if not (eleve_id and trimestre_id):
            return Response({"detail": "Paramètres « eleve » et « trimestre » requis."}, status=400)
        eleve = Eleve.objects.get(pk=eleve_id)
        lignes, moyenne_generale = calculer_bulletin(eleve, trimestre_id)
        return Response({
            "eleve": eleve.nom_complet, "matricule": eleve.matricule,
            "trimestre": trimestre_id, "lignes": lignes,
            "moyenne_generale": moyenne_generale,
        })


class BulletinPDFView(APIView):
    """Bulletin en PDF. ?eleve=<id>&trimestre=<id>"""

    def get(self, request):
        eleve_id = request.query_params.get("eleve")
        trimestre_id = request.query_params.get("trimestre")
        if not (eleve_id and trimestre_id):
            return Response({"detail": "Paramètres « eleve » et « trimestre » requis."}, status=400)
        eleve = Eleve.objects.get(pk=eleve_id)
        trimestre = Trimestre.objects.filter(pk=trimestre_id).first()
        lignes, moyenne_generale = calculer_bulletin(eleve, trimestre_id)

        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import cm
        from reportlab.lib import colors
        from reportlab.pdfgen import canvas

        buffer = BytesIO()
        largeur, hauteur = A4
        c = canvas.Canvas(buffer, pagesize=A4)

        y = hauteur - 2 * cm
        c.setFont("Helvetica-Bold", 18)
        c.drawCentredString(largeur / 2, y, "BULLETIN DE NOTES")
        y -= 0.8 * cm
        c.setFont("Helvetica", 11)
        num_trim = trimestre.numero if trimestre else "?"
        c.drawCentredString(largeur / 2, y, f"Trimestre {num_trim}")

        y -= 1.4 * cm
        c.setFont("Helvetica-Bold", 12)
        c.drawString(2 * cm, y, f"Élève : {eleve.nom_complet}")
        c.setFont("Helvetica", 11)
        c.drawString(2 * cm, y - 0.6 * cm, f"Matricule : {eleve.matricule}")

        # En-tête du tableau
        y -= 1.8 * cm
        cols = [2 * cm, 9 * cm, 11.5 * cm, 14.5 * cm, 17.5 * cm]
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(colors.HexColor("#1e293b"))
        c.drawString(cols[0], y, "Matière")
        c.drawString(cols[1], y, "Coef.")
        c.drawString(cols[2], y, "Moy./20")
        c.drawString(cols[3], y, "Points")
        c.drawString(cols[4], y, "Nb")
        y -= 0.2 * cm
        c.line(2 * cm, y, 19 * cm, y)
        y -= 0.5 * cm

        c.setFont("Helvetica", 10)
        if not lignes:
            c.drawString(cols[0], y, "Aucune note pour ce trimestre.")
            y -= 0.6 * cm
        for l in lignes:
            c.drawString(cols[0], y, str(l["matiere"])[:45])
            c.drawString(cols[1], y, str(l["coefficient"]))
            c.drawString(cols[2], y, str(l["moyenne"]))
            c.drawString(cols[3], y, str(l["points"]))
            c.drawString(cols[4], y, str(l["nb_notes"]))
            y -= 0.6 * cm
            if y < 3 * cm:
                c.showPage()
                y = hauteur - 2 * cm

        y -= 0.3 * cm
        c.line(2 * cm, y, 19 * cm, y)
        y -= 0.8 * cm
        c.setFont("Helvetica-Bold", 13)
        moy = moyenne_generale if moyenne_generale is not None else "—"
        c.drawString(2 * cm, y, f"Moyenne générale : {moy} / 20")

        c.setFont("Helvetica-Oblique", 9)
        c.drawString(2 * cm, 1.5 * cm, "Document généré automatiquement — Gestion École.")
        c.showPage()
        c.save()
        buffer.seek(0)

        reponse = HttpResponse(buffer, content_type="application/pdf")
        reponse["Content-Disposition"] = f'inline; filename="bulletin_{eleve.matricule}.pdf"'
        return reponse
