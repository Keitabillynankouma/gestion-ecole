@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title Installation - Gestion d'ecole
cd /d "%~dp0backend"
set "LOG=%~dp0backend\install.log"
echo ===== DEBUT INSTALLATION %DATE% %TIME% ===== > "%LOG%"

echo ============================================================
echo    INSTALLATION DE L'APPLICATION DE GESTION D'ECOLE
echo ============================================================
echo.

REM --- 1. Detecter Python ---
set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY ( where python >nul 2>nul && set "PY=python" )
if not defined PY (
  echo [ERREUR] Python introuvable dans le PATH. >> "%LOG%"
  echo [ERREUR] Python introuvable dans le PATH.
  echo Fermez cette fenetre et prevenez l'assistant.
  pause & exit /b 1
)
echo [OK] Python : !PY! >> "%LOG%"
echo [OK] Python detecte : !PY!

REM --- 2. Detecter psql (PostgreSQL) ---
set "PSQL="
for /d %%D in ("C:\Program Files\PostgreSQL\*") do (
  if exist "%%D\bin\psql.exe" set "PSQL=%%D\bin\psql.exe"
)
if not defined PSQL (
  echo [ERREUR] psql introuvable sous C:\Program Files\PostgreSQL. >> "%LOG%"
  echo [ERREUR] psql introuvable. PostgreSQL est-il installe ?
  pause & exit /b 1
)
echo [OK] PostgreSQL : !PSQL! >> "%LOG%"
echo [OK] PostgreSQL detecte.
echo.

REM --- 3. Mot de passe PostgreSQL (saisi par l'utilisateur) ---
echo.
echo  ^>^>^> TAPEZ votre mot de passe PostgreSQL (utilisateur "postgres")
echo       puis appuyez sur Entree.
echo.
set /p PGPW=Mot de passe postgres :
set "PGPASSWORD=!PGPW!"
echo [*] Mot de passe saisi. >> "%LOG%"
echo.

REM --- 4. Creer la base de donnees (ignore si deja existante) ---
echo [*] Creation de la base "gestion_ecole"...
echo [*] CREATE DATABASE... >> "%LOG%"
"!PSQL!" -U postgres -h localhost -p 5432 -c "CREATE DATABASE gestion_ecole;" >> "%LOG%" 2>&1

REM --- 5. Generer le fichier .env ---
echo [*] Generation du fichier .env...
(
echo SECRET_KEY=dev-!RANDOM!!RANDOM!!RANDOM!!RANDOM!-a-changer-en-production
echo DEBUG=True
echo ALLOWED_HOSTS=localhost,127.0.0.1,.localhost
echo DB_NAME=gestion_ecole
echo DB_USER=postgres
echo DB_PASSWORD=!PGPW!
echo DB_HOST=localhost
echo DB_PORT=5432
echo CORS_ALLOWED_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
)> .env
echo [OK] .env cree. >> "%LOG%"

REM --- 6. Environnement virtuel + dependances ---
echo [*] Creation de l'environnement virtuel Python...
echo [*] venv... >> "%LOG%"
!PY! -m venv venv >> "%LOG%" 2>&1
echo [*] Installation des dependances (quelques minutes, patientez)...
echo [*] pip install... >> "%LOG%"
call venv\Scripts\python.exe -m pip install --upgrade pip >> "%LOG%" 2>&1
call venv\Scripts\python.exe -m pip install -r requirements.txt >> "%LOG%" 2>&1
if errorlevel 1 (
  echo [ERREUR] Installation des dependances echouee. >> "%LOG%"
  echo [ERREUR] Installation des dependances echouee. Voir install.log
  pause & exit /b 1
)
echo [OK] dependances installees. >> "%LOG%"

REM --- 7. Migrations ---
echo [*] Preparation des migrations...
echo [*] makemigrations... >> "%LOG%"
call venv\Scripts\python.exe manage.py makemigrations comptes eleves personnel notes presences paiements tenants >> "%LOG%" 2>&1
echo [*] Application des migrations (schema public)...
echo [*] migrate_schemas --shared... >> "%LOG%"
call venv\Scripts\python.exe manage.py migrate_schemas --shared >> "%LOG%" 2>&1
if errorlevel 1 (
  echo [ERREUR] Migrations echouees (mot de passe PostgreSQL incorrect ?). >> "%LOG%"
  echo [ERREUR] Migrations echouees. Voir install.log
  pause & exit /b 1
)
echo [OK] schema public pret. >> "%LOG%"

REM --- 8. Creer la premiere ecole ---
echo [*] Creation de la premiere ecole "ecole1"...
echo [*] creer_ecole... >> "%LOG%"
call venv\Scripts\python.exe manage.py creer_ecole --nom "Mon Ecole" --schema ecole1 --domaine ecole1.localhost --admin-username directeur --admin-password Passe1234 >> "%LOG%" 2>&1
echo ===== FIN INSTALLATION OK %TIME% ===== >> "%LOG%"

echo.
echo ============================================================
echo    INSTALLATION TERMINEE
echo    Lancez ensuite : 2-lancer.bat
echo    Connexion : directeur / Passe1234
echo ============================================================
pause
