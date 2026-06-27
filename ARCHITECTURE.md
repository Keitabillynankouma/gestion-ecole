# Document d'architecture — Application de gestion d'école

## 1. Objectif

Construire une application web de **gestion complète d'école**, destinée à être
**réutilisée par plusieurs écoles** en Guinée. Chaque école doit avoir ses
données strictement **isolées** des autres, tout en partageant **une seule base
de code** et **un seul déploiement** (modèle SaaS multi-tenant).

## 2. Pile technique

| Couche | Technologie | Rôle |
|--------|-------------|------|
| Frontend | React (Vite) | Interface utilisateur |
| API | Django REST Framework | Points d'accès REST en JSON |
| Multi-tenant | django-tenants | Isolation par schéma PostgreSQL |
| Base de données | PostgreSQL | Stockage (obligatoire pour les schémas) |
| Authentification | JWT (SimpleJWT) | Jetons de connexion |

## 3. Stratégie multi-écoles (multi-tenant par schéma)

C'est le cœur de l'architecture. Avec **django-tenants** :

- Le schéma **`public`** contient la **liste des écoles** (table `tenants_ecole`)
  et leurs **sous-domaines** (table `tenants_domain`).
- Chaque école possède **son propre schéma PostgreSQL** (`ecole1`, `ecole2`, …)
  contenant une copie de **toutes les tables métier** (élèves, notes, etc.).
- À chaque requête HTTP, le middleware lit le **sous-domaine**
  (`ecole1.localhost`) et bascule automatiquement sur le bon schéma. Le code
  métier n'a donc **jamais** à filtrer par école : l'isolation est garantie par
  la base de données elle-même.

```
                 ┌──────────────────────────────────────┐
   ecole1.app ──▶│  Schéma "ecole1" : élèves, notes…     │
                 ├──────────────────────────────────────┤
   ecole2.app ──▶│  Schéma "ecole2" : élèves, notes…     │   (isolés)
                 ├──────────────────────────────────────┤
   app (public) ▶│  Schéma "public" : liste des écoles    │
                 └──────────────────────────────────────┘
```

### Apps partagées vs apps tenant

| `SHARED_APPS` (schéma public) | `TENANT_APPS` (schéma de chaque école) |
|-------------------------------|----------------------------------------|
| `tenants` (écoles + domaines) | `comptes`, `eleves`, `personnel`, `notes`, `presences`, `paiements` |

> Conséquence importante : les **utilisateurs** vivent dans le schéma de chaque
> école. Un compte créé pour l'école 1 n'existe pas pour l'école 2.

## 4. Modèle de données par module

### comptes
- `Utilisateur` (hérite de l'utilisateur Django) : `role` (Direction,
  Secrétariat, Enseignant, Comptable), `telephone`.

### eleves
- `AnneeScolaire` : libellé (« 2025-2026 »), dates, indicateur « active ».
- `Niveau` : nom, `cycle` (Primaire / Collège / Lycée), ordre.
- `Classe` : nom, `niveau`, `annee`, effectif max, professeur principal.
- `Eleve` : matricule, nom, prénom, sexe, naissance, photo, tuteur.
- `Inscription` : lie un `Eleve` à une `Classe` pour une `AnneeScolaire`.

### personnel
- `Enseignant` : matricule, identité, spécialité, statut, lien facultatif vers
  un compte de connexion.
- `PersonnelAdministratif` : secrétariat, comptabilité, surveillance…

### notes
- `Matiere` : nom, code, **coefficient**.
- `Trimestre` : 1, 2 ou 3 par année scolaire.
- `Evaluation` : classe + matière + trimestre, type (Interrogation / Devoir /
  Composition), **barème** (défaut 20).
- `Note` : note d'un élève à une évaluation, ramenée **sur 20**.
- **Bulletin** (calculé) : endpoint `/api/notes/bulletin/` → moyenne par matière
  pondérée par coefficient + moyenne générale.

### presences
- `Presence` : statut (Présent / Absent / Retard), justification, motif, par
  élève et par date.

### paiements (Guinée)
- `FraisScolarite` : montant attendu (GNF) par niveau et par année.
- `Paiement` : versement, **mode** (Espèces, **Orange Money**, **MTN Mobile
  Money**, Virement), référence de transaction.
- **Situation financière** (calculée) : endpoint `/api/paiements/situation/`.

## 5. Adaptations spécifiques à la Guinée

- Langue : **français** partout (libellés, interface).
- Fuseau horaire : `Africa/Conakry`.
- Devise : **Franc guinéen (GNF)**, montants sans décimales.
- Notation : **sur 20**, moyennes pondérées par coefficient.
- Organisation : **trois trimestres**, cycles Primaire / Collège / Lycée.
- Paiements mobiles : **Orange Money** et **MTN Mobile Money** intégrés comme
  modes de paiement.

## 6. API (principaux points d'accès)

| Méthode | URL | Description |
|---------|-----|-------------|
| POST | `/api/auth/token/` | Connexion (renvoie un JWT) |
| GET | `/api/comptes/utilisateurs/moi/` | Profil connecté |
| CRUD | `/api/eleves/eleves/` | Élèves (recherche incluse) |
| CRUD | `/api/eleves/classes/`, `/inscriptions/` | Scolarité |
| CRUD | `/api/personnel/enseignants/` | Enseignants |
| CRUD | `/api/notes/evaluations/`, `/notes/` | Notes |
| GET | `/api/notes/bulletin/?eleve=&trimestre=` | Bulletin calculé |
| CRUD | `/api/presences/presences/` | Présences |
| CRUD | `/api/paiements/paiements/`, `/frais/` | Paiements |
| GET | `/api/paiements/situation/?eleve=` | Situation financière |

## 7. Sécurité et rôles

- Authentification par **JWT** (jeton d'accès 8 h, rafraîchissement 7 j).
- Permissions par défaut : utilisateur authentifié requis.
- **Étape suivante recommandée** : permissions fines par rôle (un enseignant ne
  voit que ses classes, un comptable seulement les paiements, etc.).

## 8. Feuille de route (prochaines étapes)

1. **Permissions par rôle** côté API et masquage des menus côté React.
2. **Génération de bulletins PDF** (et reçus de paiement PDF).
3. **Pages React** pour personnel, notes, présences, paiements (le module élèves
   sert de modèle).
4. **Emploi du temps** (matières × classes × créneaux).
5. **Tableaux de bord** : taux de présence, recouvrement des frais, effectifs.
6. **SMS / notifications** aux parents (absences, soldes) via un fournisseur local.
7. **Déploiement** : serveur Linux + Gunicorn + Nginx, sauvegardes PostgreSQL,
   nom de domaine réel avec sous-domaines par école.

## 9. Pourquoi ces choix

- **django-tenants** évite de réécrire un système d'instances séparées (coûteux
  à maintenir) tout en offrant une vraie isolation des données.
- **PostgreSQL** est gratuit, robuste et le seul compatible avec l'isolation par
  schéma.
- **React + API REST** sépare clairement l'interface et la logique métier, ce qui
  facilite l'évolution et, plus tard, une éventuelle application mobile.
