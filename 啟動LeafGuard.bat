@echo off
setlocal

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"
set "SERVER_DIR=%ROOT%\server"
set "VENV_PY=%SERVER_DIR%\.venv\Scripts\python.exe"

if not exist "%VENV_PY%" (
  echo [LeafGuard] Creating virtual environment...
  python -m venv "%SERVER_DIR%\.venv"
  "%VENV_PY%" -m pip install --upgrade pip
  "%VENV_PY%" -m pip install -r "%SERVER_DIR%\requirements.txt"
)

echo [LeafGuard] Starting FastAPI backend on http://127.0.0.1:8000 ...
start "LeafGuard API" cmd /k cd /d "%SERVER_DIR%" ^&^& "%VENV_PY%" -m uvicorn app:app --reload --host 127.0.0.1 --port 8000

timeout /t 4 /nobreak >nul

if exist "%ROOT%\index.html" (
  start "" "%ROOT%\index.html"
) else if exist "%ROOT%\index" (
  start "" "%ROOT%\index"
)

endlocal