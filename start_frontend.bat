@echo off
title ThinkBot Frontend
cd /d "%~dp0frontend"

where node >nul 2>nul
if errorlevel 1 (
  echo.
  echo Node.js was not found. Install the LTS version from https://nodejs.org/
  echo Then close this window, open it again and run this file again.
  echo.
  pause
  exit /b 1
)

if not exist node_modules (
  echo Installing frontend packages - first time only, this can take a few minutes...
  call npm install
  if errorlevel 1 (
    echo npm install failed. Check your internet connection and try again.
    pause
    exit /b 1
  )
)

echo.
echo ThinkBot website is starting at http://localhost:5173
echo Make sure start_backend.bat is also running. Press Ctrl+C to stop.
echo.
call npm run dev -- --open
pause
