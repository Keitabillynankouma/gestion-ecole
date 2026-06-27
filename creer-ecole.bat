@echo off
setlocal
chcp 65001 >nul
title Creer une nouvelle ecole
cd /d "%~dp0backend"

if not exist venv\Scripts\python.exe (
  echo [ERREUR] Lancez d'abord 1-installer.bat
  pause & exit /b 1
)

echo ============================================================
echo    CREER UNE NOUVELLE ECOLE
echo ============================================================
echo.
echo Chaque ecole est totalement isolee (ses propres donnees).
echo.
set /p ECOLE_NOM=Nom de l'ecole (ex: Groupe Scolaire Sankore) :
set /p ECOLE_SCHEMA=Identifiant technique SANS espace (ex: ecole2) :
set /p ECOLE_VILLE=Ville (ex: Conakry) :
set /p ADMIN_USER=Identifiant du directeur (ex: directeur2) :
set /p ADMIN_PASS=Mot de passe du directeur :
echo.

echo [*] Creation de l'ecole et de son compte directeur...
call venv\Scripts\python.exe manage.py creer_ecole --nom "%ECOLE_NOM%" --schema "%ECOLE_SCHEMA%" --domaine "%ECOLE_SCHEMA%.localhost" --ville "%ECOLE_VILLE%" --admin-username "%ADMIN_USER%" --admin-password "%ADMIN_PASS%"
echo.

echo ============================================================
echo    TERMINE
echo    Application : http://%ECOLE_SCHEMA%.localhost:5173/
echo    Admin       : http://%ECOLE_SCHEMA%.localhost:8000/admin/
echo    Connexion   : l'identifiant et le mot de passe que vous venez de saisir.
echo ============================================================
echo (Les serveurs doivent tourner. Rien d'autre a relancer.)
pause
