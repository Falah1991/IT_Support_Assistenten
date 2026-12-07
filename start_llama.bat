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
REM Qwen2.5-7B-Instruct Q4_K_M liegt als Split-Datei vor:
REM beide Teile in modelle\ ablegen, -m zeigt auf den ersten Teil.
set "MODELL_PFAD=modelle\qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf"

if not exist "%LLAMA_EXE%" (
    echo [HINWEIS] "%LLAMA_EXE%" nicht gefunden.
    echo Bitte Pfad zu llama-server.exe in start_llama.bat anpassen.
    pause
    exit /b 1
)

if not exist "%MODELL_PFAD%" (
    echo [FEHLER] Modell nicht gefunden: "%MODELL_PFAD%"
    echo Bitte die 7B-Q4_K_M-Dateien nach modelle\ kopieren.
    pause
    exit /b 1
)
REM Groessenpruefung bewusst entfernt: cmd vergleicht nur 32-Bit-Zahlen,
REM eine 4-GB-GGUF-Datei wuerde sonst faelschlich als "zu klein" gelten.

REM -c 8192: mehr Kontext fuer Wissensbasis + Verlauf
REM -np 2:   zwei Slots: Slot 0 fuer Antworten, Slot 1 fuer die Kategorisierung
REM          (config.LLAMA_SLOT_*). So verdraengen sich die beiden Prompts nicht
REM          gegenseitig aus dem Prompt-Cache.
REM -t/-tb:  an die physische Kernzahl des Laptops anpassen (hier 6 Kerne)
REM -fa on:  Flash Attention (auf diesem Build getestet)
REM --spec-type ngram-simple: spekulatives Decoding ohne Zusatzmodell. Die
REM          Antworten uebernehmen viel Text aus dem Wissenskontext im Prompt;
REM          passende Folgetokens werden aus dem Prompt vorgeschlagen und vom
REM          Modell nur noch geprueft -> schnellere Ausgabe, gleicher Inhalt.
REM --cache-reuse 256: verschobene Prompt-Teile (z. B. bei Folgefragen) aus dem
REM          Cache wiederverwenden statt neu zu berechnen.
"%LLAMA_EXE%" -m "%MODELL_PFAD%" --host 127.0.0.1 --port 8080 -c 8192 -np 2 -t 6 -tb 6 -fa on ^
    --spec-type ngram-simple --spec-ngram-simple-size-n 6 --spec-ngram-simple-size-m 24 ^
    --cache-reuse 256
pause
