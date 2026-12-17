@echo off
title ThinkBot Backend
cd /d "%~dp0backend"

set "PY="
where python >nul 2>nul && set "PY=python"
if not defined PY (
  where py >nul 2>nul && set "PY=py -3"
)
if not defined PY (
  echo.
  echo Python was not found. Install Python 3.11 or 3.12 from https://www.python.org/downloads/
  echo During installation tick the box "Add python.exe to PATH", then run this file again.
  echo.
  pause
  exit /b 1
)

if not exist venv\Scripts\activate.bat (
  echo Creating the virtual environment - first time only...
  %PY% -m venv venv
  if errorlevel 1 (
    echo Could not create the virtual environment.
    pause
    exit /b 1
  )
)

call venv\Scripts\activate.bat
echo Installing or checking backend packages...
python -m pip install --disable-pip-version-check -q -r requirements.txt
if errorlevel 1 (
  echo Package installation failed. Check your internet connection and try again.
  pause
  exit /b 1
)

echo.
echo ThinkBot backend is starting.
echo   API:           http://127.0.0.1:8000
echo   API documents: http://127.0.0.1:8000/docs
echo Keep this window open. Press Ctrl+C to stop.
echo.
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
pause
