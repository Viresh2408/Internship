@echo off
echo Starting HCP-CRM...
echo.

REM Start Backend in new window
echo [1/2] Starting Backend...
start "HCP-CRM Backend" cmd /k "cd /d %~dp0backend && python -m uvicorn main:app --reload"

REM Wait a moment
timeout /t 2 /nobreak > nul

REM Start Frontend in new window
echo [2/2] Starting Frontend...
start "HCP-CRM Frontend" cmd /k "cd /d %~dp0frontend && npm run dev"

echo.
echo ✅ Both servers are starting in separate windows!
echo    - Backend:  http://localhost:8000
echo    - Frontend: http://localhost:5173
echo.
pause
