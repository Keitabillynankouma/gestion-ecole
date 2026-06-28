# 🚀 Déploiement en ligne (gratuit) — Neon (base) + Render (application)

Démo gratuite et durable : la **base PostgreSQL** sur **Neon** (ne s'expire pas)
et l'**application** sur **Render** (hébergement web gratuit). On obtient une URL
du type `gestion-ecole.onrender.com` avec **une école de démo**.

> Le multi-écoles par sous-domaine viendra avec un vrai nom de domaine.
> Tout le code de production s'active par variables d'environnement : ton
> installation **locale n'est pas affectée**.

---

## Étape 0 — Pousser le code à jour sur GitHub
Dans PowerShell, dans le dossier du projet :
```powershell
git add .
git commit -m "Déploiement Render + Neon"
git push
```

---

## Étape 1 — Base de données gratuite sur Neon
1. Va sur **https://neon.tech** → crée un compte (gratuit, via GitHub par ex.).
2. **Create project** : donne un nom (ex. `gestion-ecole`), région la plus proche.
3. Une fois créé, Neon affiche une **Connection string** (chaîne de connexion).
   - **Important** : désactive l'option **« Pooled connection »** pour obtenir la
     connexion *directe* (django-tenants crée des schémas, le mode « pooled »
     peut poser problème).
   - Copie cette chaîne, du type :
     `postgresql://user:password@ep-xxxx.eu-central-1.aws.neon.tech/neondb?sslmode=require`
4. **Garde-la de côté** — c'est ton `DATABASE_URL`.

---

## Étape 2 — Application sur Render
1. Va sur **https://render.com** → connecte-toi (avec GitHub).
2. **New +** → **Web Service** → connecte/sélectionne le dépôt `gestion-ecole`.
3. Render détecte le **Dockerfile**. Vérifie :
   - **Language / Runtime** : Docker
   - **Instance Type** : **Free**
   - **Branch** : `main`
4. Avant de créer, ouvre **Advanced** / **Environment Variables** et ajoute :

| Variable | Valeur |
|----------|--------|
| `DATABASE_URL` | la chaîne Neon copiée à l'étape 1 |
| `SECRET_KEY` | une longue chaîne aléatoire (voir ci-dessous) |
| `DEMO_ADMIN_USER` | `admin` |
| `DEMO_ADMIN_PASSWORD` | un mot de passe solide |
| `DEMO_NOM` | le nom de l'école de démo |

> `DEBUG`, `SERVE_FRONTEND`, `PORT` et `RENDER_EXTERNAL_HOSTNAME` sont gérés
> automatiquement. Pas besoin de les ajouter.

Pour générer une `SECRET_KEY` (PowerShell) :
```powershell
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

5. **Create Web Service**. Render construit l'image (5-10 min la première fois).

---

## Étape 3 — Suivre le déploiement
Dans l'onglet **Logs** de Render, tu dois voir :
`collectstatic` → migrations → `École démo créée` → `Domaine … associé` →
`Starting gunicorn`.

Quand le service passe **« Live »**, ouvre l'URL `https://gestion-ecole.onrender.com`.

---

## Étape 4 — Se connecter
- Page de connexion → `DEMO_ADMIN_USER` / `DEMO_ADMIN_PASSWORD`.
- Admin Django : `…onrender.com/admin/`.

---

## Mettre à jour plus tard
```powershell
git add .
git commit -m "Mise à jour"
git push
```
Render redéploie automatiquement.

---

## Bon à savoir (offre gratuite)
- **Mise en veille** : sur le plan gratuit Render, l'app « s'endort » après ~15 min
  sans visite ; la 1ʳᵉ visite suivante prend ~30-60 s à réveiller. Normal.
- **Photos / logos** : le disque Render est éphémère → les images téléversées
  peuvent disparaître à un redéploiement. Pour de la vraie production, on
  branchera un stockage objet (S3 / Cloudflare R2). À faire plus tard.
- **Une seule école** sur l'URL gratuite. Pour **plusieurs écoles par
  sous-domaine**, il faudra un **nom de domaine** + DNS *wildcard*.
- **Base Neon** : gratuite et permanente ; elle peut se mettre en veille après
  inactivité (léger délai au réveil).

---

Fais l'Étape 0, puis l'Étape 1 (Neon) — dès que tu as ta `DATABASE_URL`,
dis-le-moi : on enchaîne sur Render ensemble.
