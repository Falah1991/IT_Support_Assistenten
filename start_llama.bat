@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo ============================================================
echo   Startet den lokalen llama.cpp-Server ^(llama-server^)
echo ============================================================
echo.
echo Hinweis: Legen Sie llama-server.exe in den Unterordner llama\
echo und die GGUF-Modelldatei in den Unterordner modelle\
echo oder passen Sie die Pfade unten an.
echo.

set "LLAMA_EXE=llama\llama-server.exe"
set "MODELL_PFAD=modelle\modell.gguf"

if not exist "%LLAMA_EXE%" (
    echo [HINWEIS] "%LLAMA_EXE%" nicht gefunden.
    echo Bitte Pfad zu llama-server.exe in start_llama.bat anpassen.
    pause
    exit /b 1
)

"%LLAMA_EXE%" -m "%MODELL_PFAD%" --host 127.0.0.1 --port 8080 -c 4096
pause
