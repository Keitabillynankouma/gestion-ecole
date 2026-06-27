# 🎓 Gestion d'École — Application multi-établissements

Application complète de gestion d'école (Guinée), conçue pour être utilisée par
**plusieurs écoles**, chacune avec ses données totalement **isolées**.

- **Backend** : Django + Django REST Framework + django-tenants
- **Base de données** : PostgreSQL (multi-tenant par schéma)
- **Frontend** : React (Vite)
- **Isolation** : chaque école a son propre schéma PostgreSQL, accessible par
  un sous-domaine (ex. `ecole1.localhost`).

Modules : Élèves & inscriptions · Enseignants & personnel · Notes & bulletins ·
Présences · Paiements (Franc guinéen, Orange Money / MTN Mobile Money).

---

## 📁 Structure du projet

```
Gestion de l'ecole/
├── backend/                  # API Django
│   ├── config/               # Réglages, URLs (public + tenant), WSGI
│   ├── tenants/              # Gestion des écoles (schéma public)
│   ├── comptes/              # Utilisateurs et rôles
│   ├── eleves/               # Élèves, classes, inscriptions
│   ├── personnel/            # Enseignants et personnel
│   ├── notes/                # Matières, évaluations, notes, bulletins
│   ├── presences/            # Présences / absences
│   ├── paiements/            # Frais et paiements (GNF)
│   ├── manage.py
│   └── requirements.txt
├── frontend/                 # Application React (Vite)
│   └── src/                  # Pages, composants, client API
├── ARCHITECTURE.md           # Document d'architecture détaillé
└── README.md                 # Ce fichier
```

---

## 1️⃣ Prérequis à installer (une seule fois)

| Logiciel | Lien | Remarque |
|----------|------|----------|
| **Python 3.11+** | python.org/downloads | Cochez « Add Python to PATH » à l'installation |
| **PostgreSQL 15+** | postgresql.org/download/windows | Notez le mot de passe du superutilisateur `postgres` |
| **Node.js 18+** | nodejs.org | Pour le frontend React |
| **Visual Studio** | (déjà installé) | Avec la charge de travail « Développement Python » |

### Installer PostgreSQL (Windows) — pas à pas

1. Téléchargez l'installeur sur **postgresql.org/download/windows** (EDB).
2. Lancez-le, gardez les options par défaut.
3. **Important** : choisissez un mot de passe pour l'utilisateur `postgres` et
   **notez-le** — vous en aurez besoin dans le fichier `.env`.
4. Laissez le port par défaut **5432**.
5. À la fin, ouvrez **pgAdmin** (installé avec PostgreSQL) ou le terminal
   « SQL Shell (psql) ».

### Créer la base de données

Dans **SQL Shell (psql)** (validez les valeurs par défaut, saisissez le mot de
passe `postgres`) :

```sql
CREATE DATABASE gestion_ecole;
```

---

## 2️⃣ Configurer et lancer le backend

Ouvrez un terminal (PowerShell ou le terminal de Visual Studio) dans le dossier
`backend/`.

```powershell
cd backend

# 1. Créer et activer un environnement virtuel
python -m venv venv
venv\Scripts\activate

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Créer le fichier .env (copie du modèle)
copy .env.example .env
```

Ouvrez `.env` et renseignez **DB_PASSWORD** (le mot de passe `postgres` choisi
plus haut).

```powershell
# 4. Créer les tables du schéma public (liste des écoles)
python manage.py migrate_schemas --shared

# 5. Créer votre première école (schéma + sous-domaine + compte directeur)
python manage.py creer_ecole --nom "Mon École" --schema ecole1 ^
    --domaine ecole1.localhost --admin-username directeur --admin-password Passe1234

# 6. Lancer le serveur
python manage.py runserver
```

> **Astuce sous-domaines locaux** : sous Windows, `*.localhost` pointe
> automatiquement vers `127.0.0.1`. Vous pouvez donc ouvrir directement
> `http://ecole1.localhost:8000/admin/` sans rien configurer.

Connectez-vous à l'admin Django : `http://ecole1.localhost:8000/admin/`
(identifiants `directeur` / `Passe1234`).

---

## 3️⃣ Lancer le frontend React

Dans un **second** terminal, dossier `frontend/` :

```powershell
cd frontend
npm install
npm run dev
```

Ouvrez ensuite **`http://ecole1.localhost:5173/`** (et non `localhost`, pour que
l'application sache à quelle école vous appartenez).

Connectez-vous avec `directeur` / `Passe1234`.

---

## 4️⃣ Ajouter une autre école

Chaque nouvelle école = une commande. Ses données seront totalement isolées :

```powershell
cd backend
venv\Scripts\activate
python manage.py creer_ecole --nom "École Sainte-Marie" --schema ecole2 ^
    --domaine ecole2.localhost --admin-username directeur2 --admin-password Passe1234
```

Elle sera accessible sur `http://ecole2.localhost:5173/`.

---

## 🔑 Comptes et rôles

| Rôle | Usage |
|------|-------|
| Direction | Accès complet |
| Secrétariat | Élèves, inscriptions, présences |
| Enseignant | Saisie des notes |
| Comptable | Paiements et frais |

---

## 🛠️ Travailler dans Visual Studio

1. **Fichier → Ouvrir → Dossier…** puis sélectionnez le dossier
   `Gestion de l'ecole`.
2. Visual Studio détecte Python ; sélectionnez l'environnement `backend\venv`.
3. Ouvrez deux terminaux intégrés (un pour le backend, un pour le frontend).

---

## ❓ Dépannage rapide

- **`django_tenants` : erreur de connexion** → vérifiez `DB_PASSWORD` dans `.env`
  et que le service PostgreSQL tourne (Services Windows → `postgresql-x64`).
- **Page blanche / 401 sur le frontend** → ouvrez bien via `ecole1.localhost`
  (pas `localhost` seul) et reconnectez-vous.
- **`migrate` au lieu de `migrate_schemas`** → avec django-tenants, utilisez
  toujours `migrate_schemas` (`--shared` pour le public, sinon tous les schémas).

Consultez `ARCHITECTURE.md` pour les détails techniques et la feuille de route.
