@echo off
setlocal
chcp 65001 >nul
title Lancement - Gestion d'ecole

REM --- Backend Django (nouvelle fenetre) ---
cd /d "%~dp0backend"
if not exist venv\Scripts\python.exe (
  echo [ERREUR] L'environnement n'est pas installe. Lancez d'abord 1-installer.bat
  pause & exit /b 1
)
start "Backend Django" cmd /k "venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000"

REM --- Frontend React (nouvelle fenetre) ---
cd /d "%~dp0frontend"
if not exist node_modules (
  echo [*] Premiere installation des paquets npm ^(quelques minutes^)...
  call npm install
)
start "Frontend React" cmd /k "npm run dev"

REM --- Ouvrir le navigateur sur l'ecole 1 ---
echo Demarrage des serveurs... patientez quelques secondes.
timeout /t 10 >nul
start http://ecole1.localhost:5173/

echo.
echo Les deux serveurs tournent dans leurs propres fenetres.
echo Fermez ces fenetres pour arreter l'application.
echo.
echo  - Application   : http://ecole1.localhost:5173/
echo  - Admin Django  : http://ecole1.localhost:8000/admin/
echo  - Connexion     : directeur / Passe1234
pause
