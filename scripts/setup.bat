@echo off
setlocal
cd /d "%~dp0\.."
echo ==============================================
echo       ResolveIQ AI - First Time Setup
echo ==============================================
where python >nul 2>nul || (echo Python 3.10+ is required. & pause & exit /b 1)
where node >nul 2>nul || (echo Node.js 18+ is required. & pause & exit /b 1)
if not exist backend\venv python -m venv backend\venv
call backend\venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r backend\requirements.txt
pushd frontend
call npm install
if errorlevel 1 (popd & echo Frontend dependency installation failed. & pause & exit /b 1)
popd
echo.
echo Setup complete. Run scripts\start.bat to launch ResolveIQ AI.
pause
