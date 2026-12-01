@echo off
setlocal
cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Python is not installed. Install it from https://www.python.org and run again.
  pause
  exit /b 1
)
where npm >nul 2>nul
if errorlevel 1 (
  echo [ERROR] Node.js is not installed. Install it from https://nodejs.org and run again.
  pause
  exit /b 1
)

if not exist backend\.venv (
  echo [1/3] Setting up backend...
  python -m venv backend\.venv
  if errorlevel 1 ( pause & exit /b 1 )
  backend\.venv\Scripts\python.exe -m pip install -q -r backend\requirements.txt
  if errorlevel 1 ( pause & exit /b 1 )
)
if not exist frontend\node_modules (
  echo [2/3] Installing frontend packages...
  pushd frontend
  call npm install
  if errorlevel 1 ( popd & pause & exit /b 1 )
  popd
)

echo [3/3] Starting servers... Open http://localhost:5173 if the browser does not open.
start "ReviewMaker Backend" cmd /k "cd /d %~dp0backend && .venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000"
start "ReviewMaker Frontend" cmd /k "cd /d %~dp0frontend && npm run dev -- --host 127.0.0.1 --open"