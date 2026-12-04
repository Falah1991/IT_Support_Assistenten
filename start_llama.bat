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

REM -c 8192: mehr Kontext fuer Wissensbasis + Verlauf
REM -np 1:   nur ein Slot -> besserer Prompt-Cache fuer die Einzelplatz-App
REM -t/-tb:  an die physische Kernzahl des Laptops anpassen (hier 6 Kerne)
REM -fa on:  Flash Attention (auf diesem Build getestet)
"%LLAMA_EXE%" -m "%MODELL_PFAD%" --host 127.0.0.1 --port 8080 -c 8192 -np 1 -t 6 -tb 6 -fa on
pause
