# 🖼️ Stockage permanent des images (Cloudinary)

Cloudinary héberge les photos d'élèves et logos de façon **permanente**, avec une
offre gratuite généreuse et **sans carte bancaire**. (Sur Render gratuit, le disque
est éphémère : les images disparaissent à chaque redéploiement.)

> Activé uniquement si la variable `CLOUDINARY_URL` est présente — sinon tout reste
> sur le disque. **Rien ne change en local.**
> Les images sont rangées par école (`ecole1/eleves/photo.jpg`), donc isolées.

---

## Étape 0 — Pousser le code à jour
```powershell
git add .
git commit -m "Stockage des images sur Cloudinary"
git push
```

## Étape 1 — Créer un compte Cloudinary
1. Va sur **https://cloudinary.com** → **Sign up for free** (gratuit, pas de carte).
2. Inscription avec Google/GitHub ou email. Choisis « Programmable Media » si demandé.

## Étape 2 — Récupérer la clé `CLOUDINARY_URL`
1. Une fois connecté, va sur le **Dashboard** (Programmable Media → Dashboard).
2. Dans **Product Environment Credentials**, repère la ligne **API environment variable** :
   ```
   CLOUDINARY_URL=cloudinary://123456789012345:abcdEFGH_ijklmnop@dxxxxxxxx
   ```
3. **Copie toute la valeur** après le `=` (`cloudinary://...`).

## Étape 3 — Ajouter la variable sur Render
Service de l'app → **Environment** → ajoute :

| Variable | Valeur |
|----------|--------|
| `CLOUDINARY_URL` | `cloudinary://CLE:SECRET@NOM_DU_CLOUD` (la valeur copiée) |

> Une seule variable suffit. Render redéploie automatiquement.

## Étape 4 — Vérifier
Après le redéploiement, téléverse une **photo d'élève** (bouton « Photo ») ou un
**logo** (Mon école). L'image va sur Cloudinary (`https://res.cloudinary.com/...`)
et reste permanente, même après un redéploiement.

---

## Bon à savoir
- Les images déjà présentes avant l'activation ne sont pas migrées (à re-téléverser).
- Les **cartes scolaires PDF** affichent la photo et le logo, en local ou Cloudinary.
- Sécurité : `CLOUDINARY_URL` contient ton secret — ne le partage pas en clair.
  En cas de fuite, régénère l'API Secret dans Cloudinary (Settings → Security).
