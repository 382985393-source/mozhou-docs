@echo off
if exist "%~dp0runtime\python.exe" (
  "%~dp0runtime\python.exe" -B -m markitdown %*
) else (
  python -B -m markitdown %*
)
