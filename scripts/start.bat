@echo off
setlocal
cd /d "%~dp0\.."
if not exist backend\venv\Scripts\activate.bat (
  echo Please run scripts\setup.bat first.
  pause
  exit /b 1
)
if not exist frontend\node_modules (
  echo Frontend dependencies are missing. Run scripts\setup.bat first.
  pause
  exit /b 1
)
start "ResolveIQ API" cmd /k "cd /d ""%CD%\backend"" && call venv\Scripts\activate.bat && uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload"
start "ResolveIQ Web" cmd /k "cd /d ""%CD%\frontend"" && npm run dev"
timeout /t 3 /nobreak >nul
start http://127.0.0.1:5173
