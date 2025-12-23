@echo off
REM Start Hybrid EA Flask Server
REM This script uses the virtual environment Python directly

cls
echo.
echo ========================================
echo Hybrid EA Backend Server Startup
echo ========================================
echo.

REM Change to the Python directory
cd /d "d:\AI EA\Ollama\Python"

REM Kill any existing Python processes
taskkill /F /IM python.exe 2>nul
timeout /t 2 /nobreak

REM Start the server using the virtual environment Python
echo Starting server using venv Python...
echo.

"d:\AI EA\Ollama\.venv\Scripts\python.exe" server.py

if errorlevel 1 (
    echo.
    echo ERROR: Server failed to start
    echo.
    pause
    exit /b 1
)

pause
