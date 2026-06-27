@echo off
chcp 65001 >nul
title Mise a jour backend - Gestion d'ecole
cd /d "%~dp0backend"
set "LOG=%~dp0backend\maj.log"
echo ===== MAJ %DATE% %TIME% ===== > "%LOG%"

echo [*] Installation des dependances (reportlab, qrcode, ...)...
call venv\Scripts\python.exe -m pip install -r requirements.txt >> "%LOG%" 2>&1
echo [OK] dependances a jour. >> "%LOG%"

echo [*] Migrations de la base (nouveaux champs)...
call venv\Scripts\python.exe manage.py makemigrations >> "%LOG%" 2>&1
call venv\Scripts\python.exe manage.py migrate_schemas >> "%LOG%" 2>&1
echo [OK] base a jour. >> "%LOG%"

echo [*] Arret de l'ancien serveur backend...
taskkill /f /im python.exe >nul 2>nul
timeout /t 2 >nul

echo [*] Redemarrage du backend sur le port 8000...
start "Backend Django" cmd /k "venv\Scripts\python.exe manage.py runserver 0.0.0.0:8000"

echo.
echo ============================================================
echo    Backend relance. Laissez la nouvelle fenetre OUVERTE.
echo    Admin : http://ecole1.localhost:8000/admin/
echo    Application : http://ecole1.localhost:5173/
echo ============================================================
pause
