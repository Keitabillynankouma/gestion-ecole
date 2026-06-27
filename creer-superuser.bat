@echo off
chcp 65001 >nul
title Creer un superuser - ecole1
cd /d "%~dp0backend"

if not exist venv\Scripts\python.exe (
  echo [ERREUR] L'environnement n'est pas installe. Lancez d'abord 1-installer.bat
  pause & exit /b 1
)

echo ============================================================
echo    CREATION D'UN COMPTE ADMINISTRATEUR (SUPERUSER)
echo    pour l'ecole "ecole1"
echo ============================================================
echo.
echo Vous allez saisir :
echo   - un nom d'utilisateur (ex: admin)
echo   - une adresse email (facultatif, appuyez sur Entree pour ignorer)
echo   - un mot de passe (saisi deux fois, invisible a l'ecran)
echo.

call venv\Scripts\python.exe manage.py tenant_command createsuperuser --schema=ecole1

echo.
echo ============================================================
echo    TERMINE
echo    Connectez-vous sur : http://ecole1.localhost:8000/admin/
echo ============================================================
pause
