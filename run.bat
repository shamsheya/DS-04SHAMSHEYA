@echo off
rem Sets up (first run only) and starts the ML service, backend and frontend.
setlocal
set "ROOT=%~dp0"
set "npm_config_cache=%ROOT%.cache\npm"
set "PIP_CACHE_DIR=%ROOT%.cache\pip"
set "PYTHONUTF8=1"

cd /d "%ROOT%traffic-ml"
if not exist ".venv\Scripts\python.exe" py -3 -m venv .venv || goto :fail
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, geopandas, sklearn, joblib" 2>nul
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt || goto :fail
)
if not exist "traffic_model.pkl" (
  ".venv\Scripts\python.exe" train_model.py || goto :fail
)

cd /d "%ROOT%traffic-backend"
if not exist "node_modules" call npm ci || goto :fail
cd /d "%ROOT%traffic-frontend"
if not exist "node_modules" call npm ci || goto :fail

start "Traffic ML - port 8000" /MIN /D "%ROOT%traffic-ml" cmd /k ".venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000"
start "Traffic Backend - port 5000" /MIN /D "%ROOT%traffic-backend" cmd /k "npm start"
set "PORT=3000"
start "Traffic Frontend - port 3000" /MIN /D "%ROOT%traffic-frontend" cmd /k "npm start"

echo Starting. The browser opens http://localhost:3000 when the frontend is ready.
echo Close the three minimized service windows to stop the application.
exit /b 0

:fail
echo Setup failed. See the message above and the Troubleshooting section of README.md.
pause
exit /b 1
