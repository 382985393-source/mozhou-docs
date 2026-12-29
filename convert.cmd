@echo off
if exist "%~dp0runtime\python.exe" (
  "%~dp0runtime\python.exe" -B -m mozhou %*
) else (
  python -B -m mozhou %*
)
