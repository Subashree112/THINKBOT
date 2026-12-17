@echo off
title ThinkBot Tests
cd /d "%~dp0backend"
if not exist venv\Scripts\activate.bat (
  echo Run start_backend.bat once first so the virtual environment is created.
  pause
  exit /b 1
)
call venv\Scripts\activate.bat
python -m pytest -q
pause
