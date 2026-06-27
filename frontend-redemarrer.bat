@echo off
chcp 65001 >nul
title Frontend React (port 5173)
cd /d "%~dp0frontend"
set "DEVLOG=%~dp0frontend\dev.log"

echo [*] Arret des anciens serveurs Node/Vite...
taskkill /f /im node.exe >nul 2>nul
timeout /t 3 >nul

echo === DEV %DATE% %TIME% === > "%DEVLOG%"
echo.
echo ============================================================
echo    Serveur frontend (Vite) sur le port 5173
echo    Laissez cette fenetre OUVERTE.
echo    Application : http://ecole1.localhost:5173/
echo ============================================================
echo.
call npm run dev -- --port 5173 --strictPort > "%DEVLOG%" 2>&1
pause
