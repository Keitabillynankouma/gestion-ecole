// Configuration de toutes les ressources gérées par le moteur CRUD générique.
// Chaque clé correspond à une route /r/<clé>.
import { telechargerFichier, choisirEtEnvoyerImage } from "../api/client";

const SEXE = [
  { value: "M", label: "Masculin" },
  { value: "F", label: "Féminin" },
];

const resources = {
  // ---------------- Scolarité ----------------
  eleves: {
    title: "Élèves",
    singular: "élève",
    endpoint: "/eleves/eleves/",
    searchable: true,
    rowActions: [
      {
        label: "Photo",
        onClick: (row) => choisirEtEnvoyerImage(`/eleves/eleves/${row.id}/`, "photo"),
      },
      {
        label: "Carte",
        onClick: (row) =>
          telechargerFichier("/eleves/carte/pdf/", { eleve: row.id }, `carte_${row.matricule}.pdf`),
      },
    ],
    columns: [
      { key: "matricule", label: "Matricule" },
      { key: "nom_complet", label: "Nom complet" },
      { key: "sexe", label: "Sexe" },
      { key: "date_naissance", label: "Naissance" },
      { key: "nom_tuteur", label: "Tuteur" },
      { key: "telephone_tuteur", label: "Téléphone" },
    ],
    fields: [
      { name: "matricule", label: "Matricule", type: "text", required: true },
      { name: "nom", label: "Nom", type: "text", required: true },
      { name: "prenom", label: "Prénom(s)", type: "text", required: true },
      { name: "sexe", label: "Sexe", type: "select", options: SEXE, required: true },
      { name: "date_naissance", label: "Date de naissance", type: "date", required: true },
      { name: "lieu_naissance", label: "Lieu de naissance", type: "text" },
      { name: "nom_tuteur", label: "Nom du tuteur", type: "text" },
      { name: "telephone_tuteur", label: "Téléphone du tuteur", type: "text" },
      { name: "adresse", label: "Adresse", type: "text" },
    ],
  },

  inscriptions: {
    title: "Inscriptions",
    singular: "inscription",
    endpoint: "/eleves/inscriptions/",
    columns: [
      { key: "eleve_nom", label: "Élève" },
      { key: "classe_nom", label: "Classe" },
      { key: "statut", label: "Statut" },
      { key: "date_inscription", label: "Date" },
    ],
    fields: [
      { name: "eleve", label: "Élève", type: "ref", endpoint: "/eleves/eleves/", optionLabel: "nom_complet", required: true },
      { name: "classe", label: "Classe", type: "ref", endpoint: "/eleves/classes/", optionLabel: "nom", required: true },
      { name: "annee", label: "Année scolaire", type: "ref", endpoint: "/eleves/annees/", optionLabel: "libelle", required: true },
      {
        name: "statut", label: "Statut", type: "select",
        options: [
          { value: "INSCRIT", label: "Inscrit" },
          { value: "TRANSFERE", label: "Transféré" },
          { value: "ABANDON", label: "Abandon" },
        ],
      },
    ],
  },

  classes: {
    title: "Classes",
    singular: "classe",
    endpoint: "/eleves/classes/",
    searchable: true,
    rowActions: [
      {
        label: "Cartes PDF",
        onClick: (row) =>
          telechargerFichier("/eleves/carte/pdf/", { classe: row.id }, `cartes_${row.nom}.pdf`),
      },
    ],
    columns: [
      { key: "nom", label: "Nom" },
      { key: "niveau_nom", label: "Niveau" },
      { key: "annee_libelle", label: "Année" },
      { key: "effectif_actuel", label: "Effectif" },
      { key: "effectif_max", label: "Max" },
    ],
    fields: [
      { name: "nom", label: "Nom (laisser vide = nom du niveau)", type: "text" },
      { name: "niveau", label: "Niveau", type: "ref", endpoint: "/eleves/niveaux/", optionLabel: "nom", required: true },
      { name: "annee", label: "Année scolaire", type: "ref", endpoint: "/eleves/annees/", optionLabel: "libelle", required: true },
      { name: "effectif_max", label: "Effectif maximum", type: "number" },
      { name: "professeur_principal", label: "Professeur principal", type: "ref", endpoint: "/personnel/enseignants/", optionLabel: "nom_complet" },
    ],
  },

  niveaux: {
    title: "Niveaux",
    singular: "niveau",
    endpoint: "/eleves/niveaux/",
    columns: [
      { key: "nom", label: "Nom" },
      { key: "cycle", label: "Cycle" },
      { key: "ordre", label: "Ordre" },
    ],
    fields: [
      { name: "nom", label: "Nom du niveau", type: "text", required: true },
      {
        name: "cycle", label: "Cycle", type: "select", required: true,
        options: [
          { value: "PRIMAIRE", label: "Primaire" },
          { value: "COLLEGE", label: "Collège" },
          { value: "LYCEE", label: "Lycée" },
        ],
      },
      { name: "ordre", label: "Ordre d'affichage", type: "number" },
    ],
  },

  annees: {
    title: "Années scolaires",
    singular: "année",
    endpoint: "/eleves/annees/",
    columns: [
      { key: "libelle", label: "Libellé" },
      { key: "date_debut", label: "Début" },
      { key: "date_fin", label: "Fin" },
      { key: "active", label: "En cours" },
    ],
    fields: [
      { name: "libelle", label: "Libellé (ex. 2025-2026)", type: "text", required: true },
      { name: "date_debut", label: "Date de début", type: "date", required: true },
      { name: "date_fin", label: "Date de fin", type: "date", required: true },
      { name: "active", label: "Année en cours", type: "checkbox" },
    ],
  },

  // ---------------- Personnel ----------------
  enseignants: {
    title: "Enseignants",
    singular: "enseignant",
    endpoint: "/personnel/enseignants/",
    searchable: true,
    columns: [
      { key: "matricule", label: "Matricule" },
      { key: "nom_complet", label: "Nom complet" },
      { key: "specialite", label: "Spécialité" },
      { key: "statut", label: "Statut" },
      { key: "telephone", label: "Téléphone" },
    ],
    fields: [
      { name: "matricule", label: "Matricule", type: "text", required: true },
      { name: "nom", label: "Nom", type: "text", required: true },
      { name: "prenom", label: "Prénom(s)", type: "text", required: true },
      { name: "sexe", label: "Sexe", type: "select", options: SEXE, required: true },
      { name: "telephone", label: "Téléphone", type: "text" },
      { name: "email", label: "Email", type: "text" },
      { name: "specialite", label: "Spécialité", type: "text" },
      {
        name: "statut", label: "Statut", type: "select",
        options: [
          { value: "PERMANENT", label: "Permanent" },
          { value: "VACATAIRE", label: "Vacataire" },
          { value: "CONTRACTUEL", label: "Contractuel" },
        ],
      },
      { name: "date_embauche", label: "Date d'embauche", type: "date" },
      { name: "matieres", label: "Matières dispensées", type: "multiref", endpoint: "/notes/matieres/", optionLabel: "nom" },
    ],
  },

  administratifs: {
    title: "Personnel administratif",
    singular: "agent",
    endpoint: "/personnel/administratifs/",
    searchable: true,
    columns: [
      { key: "matricule", label: "Matricule" },
      { key: "nom", label: "Nom" },
      { key: "prenom", label: "Prénom" },
      { key: "fonction", label: "Fonction" },
      { key: "telephone", label: "Téléphone" },
    ],
    fields: [
      { name: "matricule", label: "Matricule", type: "text", required: true },
      { name: "nom", label: "Nom", type: "text", required: true },
      { name: "prenom", label: "Prénom(s)", type: "text", required: true },
      { name: "fonction", label: "Fonction", type: "text", required: true },
      { name: "telephone", label: "Téléphone", type: "text" },
      { name: "date_embauche", label: "Date d'embauche", type: "date" },
    ],
  },

  // ---------------- Notes ----------------
  matieres: {
    title: "Matières",
    singular: "matière",
    endpoint: "/notes/matieres/",
    columns: [
      { key: "nom", label: "Nom" },
      { key: "code", label: "Code" },
      { key: "coefficient", label: "Coef. par défaut" },
    ],
    fields: [
      { name: "nom", label: "Nom", type: "text", required: true },
      { name: "code", label: "Code", type: "text" },
      { name: "coefficient", label: "Coefficient par défaut (modifiable par classe)", type: "number", required: true },
    ],
  },

  trimestres: {
    title: "Trimestres",
    singular: "trimestre",
    endpoint: "/notes/trimestres/",
    columns: [
      { key: "numero", label: "Numéro" },
      { key: "date_debut", label: "Début" },
      { key: "date_fin", label: "Fin" },
    ],
    fields: [
      { name: "annee", label: "Année scolaire", type: "ref", endpoint: "/eleves/annees/", optionLabel: "libelle", required: true },
      { name: "numero", label: "Numéro (1, 2 ou 3)", type: "number", required: true },
      { name: "date_debut", label: "Date de début", type: "date" },
      { name: "date_fin", label: "Date de fin", type: "date" },
    ],
  },

  evaluations: {
    title: "Évaluations",
    singular: "évaluation",
    endpoint: "/notes/evaluations/",
    columns: [
      { key: "titre", label: "Titre" },
      { key: "type", label: "Type" },
      { key: "matiere_nom", label: "Matière" },
      { key: "classe_nom", label: "Classe" },
      { key: "date", label: "Date" },
    ],
    fields: [
      { name: "classe", label: "Classe", type: "ref", endpoint: "/eleves/classes/", optionLabel: "nom", required: true },
      { name: "matiere", label: "Matière", type: "ref", endpoint: "/notes/matieres/", optionLabel: "nom", required: true },
      { name: "trimestre", label: "Trimestre", type: "ref", endpoint: "/notes/trimestres/", optionLabel: (t) => `Trimestre ${t.numero}`, required: true },
      { name: "enseignant", label: "Enseignant", type: "ref", endpoint: "/personnel/enseignants/", optionLabel: "nom_complet" },
      {
        name: "type", label: "Type", type: "select",
        options: [
          { value: "INTERRO", label: "Interrogation" },
          { value: "DEVOIR", label: "Devoir" },
          { value: "COMPO", label: "Composition" },
        ],
      },
      { name: "titre", label: "Titre / intitulé", type: "text" },
      { name: "bareme", label: "Barème", type: "number" },
      { name: "date", label: "Date", type: "date" },
    ],
  },

  notes: {
    title: "Notes",
    singular: "note",
    endpoint: "/notes/notes/",
    columns: [
      { key: "eleve_nom", label: "Élève" },
      { key: "valeur", label: "Note" },
      { key: "valeur_sur_20", label: "/20" },
      { key: "observation", label: "Observation" },
    ],
    fields: [
      { name: "evaluation", label: "Évaluation", type: "ref", endpoint: "/notes/evaluations/", optionLabel: (e) => `${e.titre || e.type} — ${e.matiere_nom} (${e.classe_nom})`, required: true },
      { name: "eleve", label: "Élève", type: "ref", endpoint: "/eleves/eleves/", optionLabel: "nom_complet", required: true },
      { name: "valeur", label: "Note (sur le barème)", type: "number", required: true },
      { name: "observation", label: "Observation", type: "text" },
    ],
  },

  // ---------------- Présences ----------------
  presences: {
    title: "Présences",
    singular: "présence",
    endpoint: "/presences/presences/",
    columns: [
      { key: "eleve_nom", label: "Élève" },
      { key: "date", label: "Date" },
      { key: "statut", label: "Statut" },
      { key: "justifie", label: "Justifiée" },
      { key: "motif", label: "Motif" },
    ],
    fields: [
      { name: "eleve", label: "Élève", type: "ref", endpoint: "/eleves/eleves/", optionLabel: "nom_complet", required: true },
      { name: "classe", label: "Classe", type: "ref", endpoint: "/eleves/classes/", optionLabel: "nom", required: true },
      { name: "date", label: "Date", type: "date", required: true },
      {
        name: "statut", label: "Statut", type: "select",
        options: [
          { value: "PRESENT", label: "Présent" },
          { value: "ABSENT", label: "Absent" },
          { value: "RETARD", label: "Retard" },
        ],
      },
      { name: "justifie", label: "Absence justifiée", type: "checkbox" },
      { name: "motif", label: "Motif", type: "text" },
    ],
  },

  // ---------------- Paiements ----------------
  frais: {
    title: "Frais de scolarité",
    singular: "frais",
    endpoint: "/paiements/frais/",
    columns: [
      { key: "libelle", label: "Libellé" },
      { key: "niveau_nom", label: "Niveau" },
      { key: "montant", label: "Montant (GNF)" },
    ],
    fields: [
      { name: "libelle", label: "Libellé", type: "text", required: true },
      { name: "niveau", label: "Niveau", type: "ref", endpoint: "/eleves/niveaux/", optionLabel: "nom", required: true },
      { name: "annee", label: "Année scolaire", type: "ref", endpoint: "/eleves/annees/", optionLabel: "libelle", required: true },
      { name: "montant", label: "Montant attendu (GNF)", type: "number", required: true },
    ],
  },

  paiements: {
    title: "Paiements",
    singular: "paiement",
    endpoint: "/paiements/paiements/",
    rowActions: [
      {
        label: "Reçu PDF",
        onClick: (row) =>
          telechargerFichier("/paiements/recu/pdf/", { paiement: row.id }, `recu_${row.id}.pdf`),
      },
    ],
    columns: [
      { key: "eleve_nom", label: "Élève" },
      { key: "montant", label: "Montant (GNF)" },
      { key: "mode_libelle", label: "Mode" },
      { key: "reference", label: "Référence" },
      { key: "date_paiement", label: "Date" },
    ],
    fields: [
      { name: "eleve", label: "Élève", type: "ref", endpoint: "/eleves/eleves/", optionLabel: "nom_complet", required: true },
      { name: "frais", label: "Frais concerné", type: "ref", endpoint: "/paiements/frais/", optionLabel: "libelle" },
      { name: "montant", label: "Montant versé (GNF)", type: "number", required: true },
      {
        name: "mode", label: "Mode de paiement", type: "select",
        options: [
          { value: "ESPECES", label: "Espèces" },
          { value: "ORANGE_MONEY", label: "Orange Money" },
          { value: "MTN_MONEY", label: "MTN Mobile Money" },
          { value: "VIREMENT", label: "Virement bancaire" },
        ],
      },
      { name: "reference", label: "Référence / N° transaction", type: "text" },
      { name: "recu_par", label: "Reçu par", type: "text" },
    ],
  },

  salaires: {
    title: "Salaires du personnel",
    singular: "salaire",
    endpoint: "/paiements/salaires/",
    rowActions: [
      {
        label: "Fiche de paie",
        onClick: (row) =>
          telechargerFichier("/paiements/salaire/recu/pdf/", { salaire: row.id }, `fiche_paie_${row.id}.pdf`),
      },
    ],
    columns: [
      { key: "beneficiaire", label: "Bénéficiaire" },
      { key: "periode", label: "Période" },
      { key: "montant", label: "Montant (GNF)" },
      { key: "mode_libelle", label: "Mode" },
      { key: "date_paiement", label: "Date" },
    ],
    fields: [
      { name: "enseignant", label: "Enseignant (ou laisser vide)", type: "ref", endpoint: "/personnel/enseignants/", optionLabel: "nom_complet" },
      { name: "administratif", label: "Personnel administratif (ou laisser vide)", type: "ref", endpoint: "/personnel/administratifs/", optionLabel: (a) => `${a.nom} ${a.prenom}` },
      { name: "periode", label: "Période (ex. Juin 2026)", type: "text", required: true },
      { name: "montant", label: "Montant (GNF)", type: "number", required: true },
      {
        name: "mode", label: "Mode de paiement", type: "select",
        options: [
          { value: "ESPECES", label: "Espèces" },
          { value: "ORANGE_MONEY", label: "Orange Money" },
          { value: "MTN_MONEY", label: "MTN Mobile Money" },
          { value: "VIREMENT", label: "Virement bancaire" },
        ],
      },
      { name: "reference", label: "Référence / N° transaction", type: "text" },
      { name: "recu_par", label: "Payé par", type: "text" },
    ],
  },

  // ---------------- Administration ----------------
  utilisateurs: {
    title: "Utilisateurs",
    singular: "utilisateur",
    endpoint: "/comptes/utilisateurs/",
    columns: [
      { key: "username", label: "Identifiant" },
      { key: "first_name", label: "Prénom" },
      { key: "last_name", label: "Nom" },
      { key: "role", label: "Rôle" },
      { key: "is_active", label: "Actif" },
    ],
    fields: [
      { name: "username", label: "Identifiant", type: "text", required: true },
      { name: "first_name", label: "Prénom", type: "text" },
      { name: "last_name", label: "Nom", type: "text" },
      { name: "email", label: "Email", type: "text" },
      {
        name: "role", label: "Rôle", type: "select",
        options: [
          { value: "DIRECTION", label: "Direction" },
          { value: "SECRETARIAT", label: "Secrétariat" },
          { value: "ENSEIGNANT", label: "Enseignant" },
          { value: "COMPTABLE", label: "Comptable" },
        ],
      },
      { name: "telephone", label: "Téléphone", type: "text" },
      { name: "password", label: "Mot de passe (laisser vide pour ne pas changer)", type: "password" },
      { name: "is_active", label: "Compte actif", type: "checkbox" },
    ],
  },
};

export default resources;
