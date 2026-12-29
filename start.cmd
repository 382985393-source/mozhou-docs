@echo off
cd /d "%~dp0"
if exist "runtime\pythonw.exe" (
    start "" "runtime\pythonw.exe" -B -m mozhou --open
) else (
    python -B -m mozhou --open
    if errorlevel 1 pause
)

