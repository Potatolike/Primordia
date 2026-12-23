@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    set "PY=.venv\Scripts\python.exe"
) else (
    set "PY=python"
)
echo Starte Primordia v4.0 Web-App lokal (nur statische Dateien, kein Backend!)
echo Browser oeffnen: http://127.0.0.1:8000
echo Beenden mit Strg+C
"%PY%" -m http.server 8000 -d website
if errorlevel 1 (
    echo.
    echo [FEHLER] Lokaler Vorschau-Server wurde beendet.
    pause
)
