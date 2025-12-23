@echo off
REM =======================================================================
REM Hybrid EA Launcher Script
REM Purpose: Start Ollama, Python Server, and open MT5 with EA
REM =======================================================================

echo.
echo ========================================
echo   Hybrid EA System Launcher
echo ========================================
echo.

REM Get the project root directory
set PROJECT_ROOT=%~dp0

echo Project Root: %PROJECT_ROOT%

REM Check if Ollama is installed
echo.
echo Checking Ollama installation...
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Ollama not found. Please install from https://ollama.ai
    exit /b 1
)
echo [OK] Ollama is installed

REM Check if Python is installed
echo.
echo Checking Python installation...
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python not found. Please install Python 3.8+
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [OK] Python %PYTHON_VERSION% is installed

REM Create log directory if not exists
if not exist "%PROJECT_ROOT%Logs" (
    echo Creating Logs directory...
    mkdir "%PROJECT_ROOT%Logs"
)

REM Option menu
echo.
echo Select what to start:
echo [1] Start Everything (Ollama + Python Server + open logs)
echo [2] Start Ollama only
echo [3] Start Python Server only
echo [4] View Server Logs
echo [5] Test System Health
echo.
set /p OPTION="Enter choice (1-5): "

if "%OPTION%"=="1" goto start_all
if "%OPTION%"=="2" goto start_ollama
if "%OPTION%"=="3" goto start_python
if "%OPTION%"=="4" goto view_logs
if "%OPTION%"=="5" goto health_check
goto invalid

:start_all
echo.
echo ========================================
echo Starting Ollama...
echo ========================================
start "Ollama Server" cmd /k ollama serve

echo Waiting 3 seconds for Ollama to start...
timeout /t 3 /nobreak

echo.
echo ========================================
echo Starting Python Server...
echo ========================================
cd /d "%PROJECT_ROOT%Python"
start "Hybrid EA Backend" cmd /k python server.py

echo.
echo ========================================
echo System Started!
echo ========================================
echo.
echo Ollama:  http://localhost:11434
echo Server:  http://localhost:5000
echo.
echo Now:
echo 1. Open MetaTrader 5
echo 2. Attach HybridEA_V1 to a chart
echo 3. Configure Input Parameters
echo 4. Watch Expert tab for signals
echo.
pause
goto end

:start_ollama
echo.
echo Starting Ollama Server...
echo.
ollama serve
goto end

:start_python
echo.
echo Starting Python Backend Server...
echo.
cd /d "%PROJECT_ROOT%Python"
python server.py
goto end

:view_logs
echo.
echo ========================================
echo Server Logs (last 50 lines)
echo ========================================
echo.
if exist "%PROJECT_ROOT%Logs\server.log" (
    powershell -Command "Get-Content '%PROJECT_ROOT%Logs\server.log' -Tail 50"
) else (
    echo No log file found. Start the server first.
)
echo.
pause
goto end

:health_check
echo.
echo ========================================
echo System Health Check
echo ========================================
echo.

echo [1/4] Checking Ollama...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:11434/api/tags' -TimeoutSec 5; Write-Host '[OK] Ollama is running' -ForegroundColor Green } catch { Write-Host '[ERROR] Ollama is not responding. Start Ollama first.' -ForegroundColor Red }"

echo.
echo [2/4] Checking Python Server...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:5000/health' -TimeoutSec 5; Write-Host '[OK] Python Server is running' -ForegroundColor Green } catch { Write-Host '[ERROR] Python Server is not responding. Start it first.' -ForegroundColor Red }"

echo.
echo [3/4] Checking Models...
powershell -Command "try { $response = Invoke-WebRequest -Uri 'http://localhost:11434/api/tags' -TimeoutSec 5; if ($response.StatusCode -eq 200) { Write-Host '[OK] Models available' -ForegroundColor Green } else { Write-Host '[WARNING] Could not verify models' -ForegroundColor Yellow } } catch { Write-Host '[ERROR] Could not check models' -ForegroundColor Red }"

echo.
echo [4/4] Checking Logs...
if exist "%PROJECT_ROOT%Logs\server.log" (
    echo [OK] Server logs exist
) else (
    echo [WARNING] No server logs found yet
)

echo.
echo Health check complete!
echo.
pause
goto end

:invalid
echo Invalid option selected.
goto end

:end
echo.
echo Exiting...
exit /b 0
