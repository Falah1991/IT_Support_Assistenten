@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Lokaler KI-Assistent fuer den IT-Support (Windows 11)
echo ============================================================

set "PYTHON_CMD=python"
where python >nul 2>nul
if errorlevel 1 (
    if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
    ) else if exist "%LOCALAPPDATA%\Programs\Python\Python311\python.exe" (
        set "PYTHON_CMD=%LOCALAPPDATA%\Programs\Python\Python311\python.exe"
    ) else (
        echo [FEHLER] Python wurde nicht gefunden. Bitte Python 3.11+ installieren.
        pause
        exit /b 1
    )
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/2] Erstelle virtuelle Python-Umgebung ^(.venv^)...
    "%PYTHON_CMD%" -m venv .venv
    if errorlevel 1 (
        echo [FEHLER] Konnte .venv nicht erstellen.
        pause
        exit /b 1
    )

    echo [2/2] Installiere Pakete aus dem lokalen Ordner wheels\ ^(offline^)...
    if exist "wheels\*.whl" (
        ".venv\Scripts\pip.exe" install --no-index --find-links wheels -r requirements.txt
    ) else (
        ".venv\Scripts\pip.exe" install -r requirements.txt
    )
    if errorlevel 1 (
        echo [FEHLER] Paketinstallation fehlgeschlagen.
        pause
        exit /b 1
    )
)

set "GRADIO_ANALYTICS_ENABLED=False"
echo.
echo Starte Gradio-Oberflaeche auf http://127.0.0.1:7860 ...
echo ^(Zum Beenden dieses Fenster schliessen oder Strg+C druecken^)
echo.
".venv\Scripts\python.exe" app.py
pause
