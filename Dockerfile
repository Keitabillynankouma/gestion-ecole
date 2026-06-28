# =====================================================================
# Image unique : build du frontend React + backend Django (Railway)
# =====================================================================

# ---- Étape 1 : compilation du frontend React ----
FROM node:20-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# ---- Étape 2 : backend Django (sert l'API + le frontend compilé) ----
FROM python:3.11-slim
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    SERVE_FRONTEND=1 \
    DEBUG=False
WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq-dev gcc \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./
COPY --from=frontend /app/frontend/dist ./frontend_dist

EXPOSE 8000

# Au démarrage : fichiers statiques, migrations, école démo, puis serveur.
CMD python manage.py collectstatic --noinput \
 && python manage.py migrate_schemas --shared \
 && python manage.py deployer_demo \
 && python manage.py migrate_schemas \
 && gunicorn config.wsgi:application --bind 0.0.0.0:${PORT:-8000} --workers ${WEB_CONCURRENCY:-2} --timeout 120
