@echo off
setlocal
chcp 65001 >nul
title Reparer la connexion - ecole1
cd /d "%~dp0backend"
set "LOG=%~dp0backend\login.log"

if not exist venv\Scripts\python.exe (
  echo [ERREUR] Lancez d'abord 1-installer.bat
  pause & exit /b 1
)

echo ============================================================
echo    CREER / REINITIALISER UN COMPTE ADMINISTRATEUR (ecole1)
echo ============================================================
echo.
set /p ADMIN_USER=Identifiant souhaite (ex: admin) :
set /p ADMIN_PASSWORD=Mot de passe souhaite :
echo.
echo [*] Enregistrement du compte...
call venv\Scripts\python.exe manage.py definir_admin --schema ecole1 --username "%ADMIN_USER%" > "%LOG%" 2>&1
type "%LOG%"
echo.
echo ============================================================
echo    Si vous voyez "cree" ou "mis a jour" ci-dessus, c'est bon.
echo    Connectez-vous sur http://ecole1.localhost:5173/
echo ============================================================
pause
