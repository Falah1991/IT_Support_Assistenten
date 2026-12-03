@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo Starte im MOCK-Modus (ohne llama-server)...
set "MOCK_LLM=1"
call start.bat
