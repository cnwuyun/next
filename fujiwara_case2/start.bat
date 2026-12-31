@echo off
setlocal
cd /d "%~dp0"
title NEXTY Electronics - Demo Server
set PORT=8010

echo ============================================================
echo   NEXTY Electronics - Sales / Purchase / Inventory Demo
echo ============================================================
echo.

rem Stop any process that is already listening on the port
echo [1/4] Checking port %PORT%...
for /f %%a in ('powershell -NoProfile -Command "(Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1 -ExpandProperty OwningProcess)"') do (
  echo [WARN] Port %PORT% is in use by PID %%a. Stopping it...
  taskkill /F /PID %%a >nul 2>&1
  ping -n 3 127.0.0.1 >nul
)

powershell -NoProfile -Command "if (Get-NetTCPConnection -LocalPort %PORT% -State Listen -ErrorAction SilentlyContinue) { exit 1 } else { exit 0 }"
if errorlevel 1 (
  echo [ERROR] Port %PORT% is still in use. Stop it manually or run this file as administrator.
  pause
  exit /b 1
)
echo [OK] Port %PORT% is available.
echo.

echo [2/4] Checking Python...
where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python was not found. Please check your PATH.
  pause
  exit /b 1
)

echo [3/4] Checking dependencies...
python -c "import fastapi, uvicorn, deepagents" >nul 2>nul
if errorlevel 1 (
  echo [INFO] Installing required packages...
  python -m pip install -r requirements.txt
  if errorlevel 1 (
    echo [ERROR] Failed to install required packages.
    pause
    exit /b 1
  )
)

if not exist ".env" (
  echo [WARN] .env not found. Please configure the API key using .env.example.
  echo.
)

echo [4/4] Starting server... http://127.0.0.1:%PORT%
echo Press Ctrl+C to stop.
echo.

python -m uvicorn app.main:app --host 127.0.0.1 --port %PORT%
set EXITCODE=%ERRORLEVEL%

echo.
echo Server stopped. (exit code: %EXITCODE%)
pause
