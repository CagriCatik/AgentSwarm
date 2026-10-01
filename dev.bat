@echo off
setlocal enabledelayedexpansion

set "ROOT=%~dp0"
set "MODE=%~1"
if "%MODE%"=="" set "MODE=full"

if /I "%MODE%"=="help" goto :help_ok
if /I "%MODE%"=="--help" goto :help_ok
if /I "%MODE%"=="-h" goto :help_ok

cd /d "%ROOT%"

echo.
echo AgentSwarm dev launcher
echo =======================
echo Mode: %MODE%
echo Root: %ROOT%
echo.

if not exist "%ROOT%.venv\Scripts\python.exe" (
  echo [setup] Creating Python virtual environment...
  py -3.11 -m venv "%ROOT%.venv"
  if errorlevel 1 (
    echo [error] Could not create .venv. Install Python 3.11+ and try again.
    exit /b 1
  )
)

if /I "%MODE%"=="install" goto :install
if /I "%MODE%"=="backend" goto :backend
if /I "%MODE%"=="frontend" goto :frontend
if /I "%MODE%"=="full" goto :full
if /I "%MODE%"=="docs" goto :docs

echo [error] Unknown mode "%MODE%".
goto :help

:install
call :install_backend || exit /b 1
call :install_frontend || exit /b 1
echo.
echo [ok] Development dependencies are installed.
exit /b 0

:backend
call :install_backend || exit /b 1
echo [run] Starting backend on http://127.0.0.1:8006 ...
echo [docs] Backend API docs: http://127.0.0.1:8006/docs
echo [docs] OpenAPI schema:    http://127.0.0.1:8006/openapi.json
"%ROOT%.venv\Scripts\python.exe" "%ROOT%main.py"
exit /b %errorlevel%

:frontend
call :install_frontend || exit /b 1
echo [run] Starting frontend dev server on http://127.0.0.1:5173 ...
cd /d "%ROOT%frontend"
npm run dev
exit /b %errorlevel%

:full
call :install_backend || exit /b 1
call :install_frontend || exit /b 1
echo [run] Opening backend and frontend dev servers in separate windows...
start "AgentSwarm Backend :8006" cmd /k ""%ROOT%.venv\Scripts\python.exe" "%ROOT%main.py""
start "AgentSwarm Frontend :5173" cmd /k "cd /d "%ROOT%frontend" && npm run dev"
echo.
echo Backend:  http://127.0.0.1:8006
echo API docs: http://127.0.0.1:8006/docs
echo OpenAPI:  http://127.0.0.1:8006/openapi.json
echo Frontend: http://127.0.0.1:5173
echo.
echo Close the opened command windows to stop the dev servers.
exit /b 0

:docs
echo [docs] Opening backend API documentation...
echo [docs] If the page does not load, start the backend first with: dev.bat backend
start "" "http://127.0.0.1:8006/docs"
exit /b 0

:install_backend
echo [setup] Checking Python dependencies...
"%ROOT%.venv\Scripts\python.exe" -m pip --version >nul 2>nul
if errorlevel 1 (
  "%ROOT%.venv\Scripts\python.exe" -m ensurepip --upgrade
  if errorlevel 1 exit /b 1
)
"%ROOT%.venv\Scripts\python.exe" -m pip install -r "%ROOT%requirements.txt"
if errorlevel 1 exit /b 1
exit /b 0

:install_frontend
where npm >nul 2>nul
if errorlevel 1 (
  echo [error] npm was not found. Install Node.js 18+ and try again.
  exit /b 1
)
if not exist "%ROOT%frontend\node_modules" (
  echo [setup] Installing frontend dependencies...
  cd /d "%ROOT%frontend"
  npm install
  if errorlevel 1 exit /b 1
) else (
  echo [setup] Frontend dependencies already installed.
)
exit /b 0

:help
call :print_help
exit /b 1

:help_ok
call :print_help
exit /b 0

:print_help
echo.
echo Usage:
echo   dev.bat             Start backend and frontend dev servers
echo   dev.bat full        Same as above
echo   dev.bat backend     Start only the FastAPI backend on port 8006
echo   dev.bat frontend    Start only the Vite frontend on port 5173
echo   dev.bat docs        Open backend Swagger API docs in the browser
echo   dev.bat install     Install backend and frontend dependencies only
echo.
exit /b 0
