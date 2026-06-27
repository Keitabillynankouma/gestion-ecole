# 🚀 Déploiement en ligne (démo gratuite sur Railway)

Ce guide met en ligne une **démo d'une seule école**, accessible sur une URL
Railway (ex. `gestion-ecole-production.up.railway.app`). Le multi-écoles par
sous-domaine viendra quand tu auras un vrai nom de domaine.

> Tout le code de production s'active par variables d'environnement : ton
> installation **locale n'est pas affectée**.

---

## Ce dont tu as besoin
- Un compte **GitHub** (gratuit) — https://github.com
- Un compte **Railway** (gratuit) — https://railway.app
- **Git** installé (tu l'as déjà : « Git CMD »).

---

## Étape 1 — Mettre le projet sur GitHub

Dans le dossier du projet, ouvre un terminal (PowerShell) et lance :

```powershell
cd "C:\Users\DNTCP\OneDrive\Documents\Claude\Projects\Gestion de l'ecole"
git init
git add .
git commit -m "Application de gestion d'école"
```

> Le `.gitignore` exclut déjà `venv`, `node_modules`, `.env`, `media` — donc
> aucun secret ni gros dossier n'est envoyé.

Crée ensuite un dépôt **vide** sur GitHub (bouton « New repository », ne coche
rien). GitHub t'affiche deux lignes à copier, du type :

```powershell
git remote add origin https://github.com/TON-COMPTE/gestion-ecole.git
git branch -M main
git push -u origin main
```

---

## Étape 2 — Créer le projet Railway

1. Sur **railway.app** → **New Project** → **Deploy from GitHub repo**.
2. Autorise Railway à accéder à ton dépôt, puis sélectionne `gestion-ecole`.
3. Railway détecte le **Dockerfile** et lance un premier build (il échouera tant
   que la base de données et les variables ne sont pas là — c'est normal).

---

## Étape 3 — Ajouter la base de données PostgreSQL

1. Dans le projet Railway : **New** → **Database** → **Add PostgreSQL**.
2. Railway crée un service « Postgres ».

---

## Étape 4 — Variables d'environnement

Va sur le service de l'**application** (pas la base) → onglet **Variables** →
ajoute :

| Variable | Valeur |
|----------|--------|
| `DATABASE_URL` | `${{Postgres.DATABASE_URL}}` *(référence vers la base)* |
| `SECRET_KEY` | une longue chaîne aléatoire (voir ci-dessous) |
| `DEMO_ADMIN_USER` | `admin` |
| `DEMO_ADMIN_PASSWORD` | un mot de passe solide de ton choix |
| `DEMO_NOM` | le nom de l'école de démo |

> `DEBUG`, `SERVE_FRONTEND`, `PORT` et `RAILWAY_PUBLIC_DOMAIN` sont gérés
> automatiquement (Dockerfile / Railway). Pas besoin de les ajouter.

Pour générer une `SECRET_KEY`, tu peux coller dans PowerShell :
```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

---

## Étape 5 — Générer l'URL publique, puis redéployer

1. Service de l'application → **Settings** → **Networking** → **Generate Domain**.
   Railway crée une URL (ex. `gestion-ecole-production.up.railway.app`).
2. **Important** : déclenche un **redéploiement** (onglet Deployments → « Redeploy »)
   pour que l'école démo soit reliée à cette URL.

---

## Étape 6 — Vérifier

- Ouvre l'URL Railway dans ton navigateur → la page de connexion doit s'afficher.
- Connecte-toi avec `DEMO_ADMIN_USER` / `DEMO_ADMIN_PASSWORD`.
- L'**admin Django** est sur `…up.railway.app/admin/`.

Dans les **logs** du service tu dois voir : `collectstatic`, les migrations,
`École démo créée`, `Domaine … associé`, puis `Starting gunicorn`.

---

## Mettre à jour l'application plus tard
Il suffit de pousser tes changements :
```powershell
git add .
git commit -m "Mise à jour"
git push
```
Railway redéploie automatiquement (migrations incluses).

---

## Points à connaître (démo gratuite)
- **Photos / logos** : le stockage Railway est *éphémère* — les images
  téléversées peuvent disparaître à un redéploiement. Pour de la vraie
  production, on branchera un stockage objet (S3 / Cloudflare R2). À faire plus
  tard.
- **Une seule école** sur l'URL gratuite. Pour **plusieurs écoles par
  sous-domaine** (`ecole2.tondomaine.com`), il faut un **nom de domaine** +
  DNS *wildcard*. On le configurera ensemble le moment venu.
- **Ajouter une école** une fois en ligne : depuis Railway, ouvre un terminal
  sur le service (icône `>` / « Shell ») et lance
  `python manage.py creer_ecole --nom "…" --schema ecole2 --domaine ecole2.tondomaine.com --admin-username … --admin-password …`
  (nécessite le domaine configuré).

---

Quand tu es prêt, fais l'Étape 1, puis dis-moi — on continue ensemble dans
Railway via le navigateur.
