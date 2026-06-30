from io import BytesIO

from django.db import connection, transaction
from django.http import HttpResponse
from rest_framework import viewsets, filters
from rest_framework.views import APIView
from rest_framework.response import Response

from comptes.permissions import role_permission, SECRETARIAT
from .models import AnneeScolaire, Niveau, Classe, Eleve, Inscription
from .serializers import (
    AnneeScolaireSerializer, NiveauSerializer, ClasseSerializer,
    EleveSerializer, InscriptionSerializer,
)

# Lecture pour tous les connectés, écriture réservée au secrétariat (+ direction).
EcritureSecretariat = role_permission(lecture=None, ecriture={SECRETARIAT})


class AnneeScolaireViewSet(viewsets.ModelViewSet):
    queryset = AnneeScolaire.objects.all()
    serializer_class = AnneeScolaireSerializer
    permission_classes = [EcritureSecretariat]


class NiveauViewSet(viewsets.ModelViewSet):
    queryset = Niveau.objects.all()
    serializer_class = NiveauSerializer
    permission_classes = [EcritureSecretariat]


class ClasseViewSet(viewsets.ModelViewSet):
    queryset = Classe.objects.select_related("niveau", "annee").all()
    serializer_class = ClasseSerializer
    permission_classes = [EcritureSecretariat]
    filter_backends = [filters.SearchFilter]
    search_fields = ["nom"]


class EleveViewSet(viewsets.ModelViewSet):
    queryset = Eleve.objects.all()
    serializer_class = EleveSerializer
    permission_classes = [EcritureSecretariat]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["matricule", "nom", "prenom", "telephone_tuteur"]
    ordering_fields = ["nom", "date_enregistrement"]


class InscriptionViewSet(viewsets.ModelViewSet):
    queryset = Inscription.objects.select_related("eleve", "classe", "annee").all()
    serializer_class = InscriptionSerializer
    permission_classes = [EcritureSecretariat]

    def get_queryset(self):
        qs = super().get_queryset()
        classe = self.request.query_params.get("classe")
        annee = self.request.query_params.get("annee")
        if classe:
            qs = qs.filter(classe_id=classe)
        if annee:
            qs = qs.filter(annee_id=annee)
        return qs


class InscriptionRapideView(APIView):
    """
    Inscrit un élève en une seule opération : crée l'élève (s'il n'existe pas),
    récupère/crée la classe correspondant au NIVEAU pour l'année (le niveau suffit),
    puis crée l'inscription. L'élève apparaît ensuite dans la liste des élèves.

    Corps attendu : matricule, nom, prenom, sexe, date_naissance, [lieu_naissance,
    nom_tuteur, telephone_tuteur, adresse], niveau (id), annee (id).
    """
    permission_classes = [EcritureSecretariat]

    def post(self, request):
        d = request.data
        # On peut fournir soit une classe existante (cas multi-classes : 6ème A,
        # 6ème B...), soit un niveau (+ année) — dans ce cas une classe au nom du
        # niveau est créée si elle n'existe pas encore.
        classe_id = d.get("classe")
        niveau_id = d.get("niveau")
        annee_id = d.get("annee")
        if not classe_id and not (niveau_id and annee_id):
            return Response(
                {"detail": "Indiquez une classe, ou un niveau et une année."}, status=400
            )
        for champ in ("matricule", "nom", "prenom", "sexe", "date_naissance"):
            if not d.get(champ):
                return Response({"detail": f"Le champ « {champ} » est requis."}, status=400)

        try:
            with transaction.atomic():
                if classe_id:
                    classe = Classe.objects.select_related("annee").get(pk=classe_id)
                    annee = classe.annee
                else:
                    niveau = Niveau.objects.get(pk=niveau_id)
                    annee = AnneeScolaire.objects.get(pk=annee_id)
                    classe = Classe.objects.filter(niveau=niveau, annee=annee).first()
                    if not classe:
                        classe = Classe.objects.create(niveau=niveau, annee=annee, nom=niveau.nom)

                eleve, eleve_cree = Eleve.objects.get_or_create(
                    matricule=d["matricule"],
                    defaults={
                        "nom": d["nom"],
                        "prenom": d["prenom"],
                        "sexe": d["sexe"],
                        "date_naissance": d["date_naissance"],
                        "lieu_naissance": d.get("lieu_naissance", ""),
                        "nom_tuteur": d.get("nom_tuteur", ""),
                        "telephone_tuteur": d.get("telephone_tuteur", ""),
                        "adresse": d.get("adresse", ""),
                    },
                )

                inscription, insc_cree = Inscription.objects.get_or_create(
                    eleve=eleve, annee=annee, defaults={"classe": classe}
                )
        except Classe.DoesNotExist:
            return Response({"detail": "Classe introuvable."}, status=404)
        except Niveau.DoesNotExist:
            return Response({"detail": "Niveau introuvable."}, status=404)
        except AnneeScolaire.DoesNotExist:
            return Response({"detail": "Année introuvable."}, status=404)

        return Response(
            {
                "eleve_id": eleve.id,
                "eleve": eleve.nom_complet,
                "classe": classe.nom,
                "nouvel_eleve": eleve_cree,
                "nouvelle_inscription": insc_cree,
            },
            status=201,
        )


def _infos_scolarite(eleve):
    """Renvoie (classe_nom, annee_libelle) d'après l'inscription la plus récente."""
    insc = (
        Inscription.objects.filter(eleve=eleve)
        .select_related("classe", "annee")
        .order_by("-date_inscription")
        .first()
    )
    if insc:
        return insc.classe.nom, insc.annee.libelle
    return "—", "—"


def _dessiner_drapeau(c, x, y, w, h):
    """Dessine le drapeau guinéen (rouge, jaune, vert) dans le rectangle donné."""
    from reportlab.lib import colors
    band = w / 3.0
    for i, coul in enumerate(("#CE1126", "#FCD116", "#009460")):
        c.setFillColor(colors.HexColor(coul))
        c.rect(x + i * band, y, band, h, stroke=0, fill=1)
    c.setStrokeColor(colors.HexColor("#94a3b8"))
    c.setLineWidth(0.4)
    c.rect(x, y, w, h, stroke=1, fill=0)


def _image_reader(filefield):
    """ImageReader depuis un champ fichier : disque local (path) ou distant (Cloudinary)."""
    from reportlab.lib.utils import ImageReader
    if not filefield:
        return None
    try:
        return ImageReader(filefield.path)  # stockage disque
    except Exception:
        pass
    try:
        filefield.open("rb")  # stockage distant : on lit le contenu
        contenu = filefield.read()
        filefield.close()
        return ImageReader(BytesIO(contenu))
    except Exception:
        return None


def _dessiner_carte(c, x, y, w, h, ecole, eleve, classe_nom, annee_lib):
    """Dessine une carte scolaire (officielle) au format CR80, coin bas-gauche (x, y)."""
    from reportlab.lib import colors
    from reportlab.lib.units import mm
    from reportlab.lib.utils import ImageReader

    primaire = colors.HexColor("#4f46e5")

    # Cadre
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.setLineWidth(0.8)
    c.roundRect(x, y, w, h, 3 * mm, stroke=1, fill=0)

    # --- Bandeau officiel (haut) : drapeau + République + devise ---
    _dessiner_drapeau(c, x + 2.5 * mm, y + h - 6 * mm, 9 * mm, 4 * mm)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 6)
    c.drawCentredString(x + w / 2 + 4 * mm, y + h - 3 * mm, "REPUBLIQUE DE GUINEE")
    c.setFont("Helvetica-Oblique", 5)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawCentredString(x + w / 2 + 4 * mm, y + h - 5.4 * mm, "Travail  -  Justice  -  Solidarite")
    c.setStrokeColor(colors.HexColor("#e2e8f0"))
    c.setLineWidth(0.5)
    c.line(x + 2 * mm, y + h - 7 * mm, x + w - 2 * mm, y + h - 7 * mm)

    # --- Bandeau école (indigo) ---
    bande_y = y + h - 15 * mm
    c.setFillColor(primaire)
    c.rect(x, bande_y, w, 8 * mm, stroke=0, fill=1)

    tx = x + 3 * mm
    try:
        img_logo = _image_reader(getattr(ecole, "logo", None))
        if img_logo:
            c.drawImage(img_logo, x + 1.5 * mm, bande_y + 0.5 * mm,
                        width=7 * mm, height=7 * mm, mask="auto", preserveAspectRatio=True)
            tx = x + 10 * mm
    except Exception:
        pass

    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.5)
    nom_ecole = (ecole.nom if ecole else "Ecole")[:34]
    c.drawString(tx, bande_y + 4.4 * mm, nom_ecole)
    ville = getattr(ecole, "ville", "") if ecole else ""
    if ville:
        c.setFont("Helvetica", 6)
        c.drawString(tx, bande_y + 1.5 * mm, str(ville)[:34])

    # --- Titre + année ---
    c.setFillColor(primaire)
    c.setFont("Helvetica-Bold", 7)
    c.drawString(x + 3 * mm, y + h - 18.5 * mm, f"CARTE SCOLAIRE  -  {annee_lib}")

    # --- Photo (remontée, juste sous le titre) ---
    photo_w, photo_h = 18 * mm, 22 * mm
    px = x + 3 * mm
    py = y + h - 42 * mm  # haut de la photo à ~20mm du sommet
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.setLineWidth(0.6)
    c.rect(px, py, photo_w, photo_h, stroke=1, fill=0)
    dessine_photo = False
    try:
        img_photo = _image_reader(eleve.photo)
        if img_photo:
            c.drawImage(img_photo, px, py, width=photo_w, height=photo_h,
                        mask="auto", preserveAspectRatio=True)
            dessine_photo = True
    except Exception:
        dessine_photo = False
    if not dessine_photo:
        c.setFont("Helvetica", 6)
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.drawCentredString(px + photo_w / 2, py + photo_h / 2, "Photo")

    # --- Informations ---
    ix = px + photo_w + 4 * mm
    iy = y + h - 22 * mm
    lignes = [
        ("Nom", eleve.nom_complet),
        ("Matricule", eleve.matricule),
        ("Classe", classe_nom),
        ("Ne(e) le", eleve.date_naissance.strftime("%d/%m/%Y") if eleve.date_naissance else "-"),
    ]
    for label, valeur in lignes:
        c.setFont("Helvetica-Bold", 6.8)
        c.setFillColor(colors.HexColor("#64748b"))
        c.drawString(ix, iy, f"{label} :")
        c.setFont("Helvetica", 7.5)
        c.setFillColor(colors.HexColor("#1e293b"))
        c.drawString(ix + 14 * mm, iy, str(valeur)[:22])
        iy -= 4.8 * mm

    # --- QR code (matricule) en bas à droite ---
    try:
        import qrcode
        qr_img = qrcode.make(eleve.matricule)
        buf = BytesIO()
        qr_img.save(buf, format="PNG")
        buf.seek(0)
        qr_size = 14 * mm
        c.drawImage(ImageReader(buf), x + w - qr_size - 3 * mm, y + 2.5 * mm,
                    width=qr_size, height=qr_size)
    except Exception:
        pass


class CarteScolairePDFView(APIView):
    """
    Génère une ou plusieurs cartes scolaires en PDF.
    Paramètres : ?eleve=<id>  (une carte)  OU  ?classe=<id>  (toute la classe).
    """

    def get(self, request):
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas

        eleve_id = request.query_params.get("eleve")
        classe_id = request.query_params.get("classe")

        # Construit la liste (eleve, classe_nom, annee_lib)
        elements = []
        if eleve_id:
            eleve = Eleve.objects.filter(pk=eleve_id).first()
            if not eleve:
                return Response({"detail": "Élève introuvable."}, status=404)
            classe_nom, annee_lib = _infos_scolarite(eleve)
            elements.append((eleve, classe_nom, annee_lib))
        elif classe_id:
            inscriptions = (
                Inscription.objects.filter(classe_id=classe_id)
                .select_related("eleve", "classe", "annee")
            )
            for insc in inscriptions:
                elements.append((insc.eleve, insc.classe.nom, insc.annee.libelle))
            if not elements:
                return Response({"detail": "Aucun élève inscrit dans cette classe."}, status=404)
        else:
            return Response({"detail": "Paramètre « eleve » ou « classe » requis."}, status=400)

        ecole = getattr(connection, "tenant", None)

        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=A4)
        largeur, hauteur = A4

        carte_w, carte_h = 85.6 * mm, 54 * mm
        marge_x = 12.9 * mm
        gap_x = 12.9 * mm
        positions_x = [marge_x, marge_x + carte_w + gap_x]
        gap_y = 4.5 * mm
        haut = hauteur - gap_y - carte_h

        col = 0
        y = haut
        for eleve, classe_nom, annee_lib in elements:
            x = positions_x[col]
            _dessiner_carte(c, x, y, carte_w, carte_h, ecole, eleve, classe_nom, annee_lib)
            col += 1
            if col >= 2:
                col = 0
                y -= carte_h + gap_y
                if y < gap_y:
                    c.showPage()
                    y = haut

        c.showPage()
        c.save()
        buffer.seek(0)

        nom = f"carte_{eleve.matricule}" if eleve_id else f"cartes_classe_{classe_id}"
        reponse = HttpResponse(buffer, content_type="application/pdf")
        reponse["Content-Disposition"] = f'inline; filename="{nom}.pdf"'
        return reponse
