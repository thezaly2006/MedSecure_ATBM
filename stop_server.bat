@echo off
cd /d "%~dp0"
echo Stopping existing Uvicorn/Python servers on ports 8000 and 8001...
for /f "tokens=5" %%P in ('netstat -ano ^| findstr ":8000 \|:8001 " ^| findstr LISTENING') do (
    echo Killing PID %%P
    taskkill /PID %%P /F >nul 2>&1
)
echo Done.
pause
