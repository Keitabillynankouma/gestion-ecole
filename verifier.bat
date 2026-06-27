@echo off
chcp 65001 >nul
title Verification complete - Gestion d'ecole
cd /d "%~dp0backend"
set "LOG=%~dp0backend\verif.log"
echo ===== VERIFICATION %DATE% %TIME% ===== > "%LOG%"

echo [1/2] Controle d'integrite Django (manage.py check)...
echo --- manage.py check --- >> "%LOG%"
call venv\Scripts\python.exe manage.py check >> "%LOG%" 2>&1

echo [2/2] Test fonctionnel (donnees fictives, annulees a la fin)...
echo. >> "%LOG%"
echo --- verifier_systeme --- >> "%LOG%"
call venv\Scripts\python.exe manage.py verifier_systeme --schema ecole1 >> "%LOG%" 2>&1

echo.
echo ============================================================
type "%LOG%"
echo ============================================================
echo Resultat ci-dessus (aussi dans backend\verif.log).
pause
