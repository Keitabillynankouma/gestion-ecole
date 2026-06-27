@echo off
chcp 65001 >nul
title Frontend React - Gestion d'ecole
cd /d "%~dp0frontend"
set "LOG=%~dp0frontend\npm.log"
set "DEVLOG=%~dp0frontend\dev.log"
echo ===== NPM %DATE% %TIME% ===== > "%LOG%"

echo [*] Verification de npm...
where npm >nul 2>nul
if errorlevel 1 (
  echo [ERREUR] npm introuvable dans le PATH. >> "%LOG%"
  echo [ERREUR] npm introuvable. Node.js est-il installe ?
  pause & exit /b 1
)

echo [*] Nettoyage de l'ancien node_modules (incomplet)...
if exist node_modules rmdir /s /q node_modules
if exist package-lock.json del /q package-lock.json

echo [*] Installation COMPLETE des paquets npm (2-5 minutes, patientez)...
echo [*] npm install... >> "%LOG%"
call npm install >> "%LOG%" 2>&1
if errorlevel 1 (
  echo [ERREUR] npm install a echoue. Voir frontend\npm.log >> "%LOG%"
  echo [ERREUR] npm install a echoue. Voir frontend\npm.log
  pause & exit /b 1
)
echo [OK] paquets installes. >> "%LOG%"
echo [OK] Installation terminee.

echo.
echo ============================================================
echo    Demarrage du serveur frontend (Vite)...
echo    Laissez cette fenetre OUVERTE.
echo    Application : http://ecole1.localhost:5173/
echo ============================================================
echo [*] npm run dev... >> "%LOG%"
call npm run dev > "%DEVLOG%" 2>&1
pause
