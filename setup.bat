@echo off
REM =======================================================================
REM Hybrid EA - Quick Setup Script
REM Purpose: Install and setup everything automatically
REM =======================================================================

echo.
echo ========================================
echo   Hybrid EA - Automatic Setup
echo ========================================
echo.

setlocal enabledelayedexpansion

set PROJECT_ROOT=%~dp0

:check_ollama
echo.
echo [1/4] Checking Ollama installation...
where ollama >nul 2>nul
if %errorlevel% neq 0 (
    echo [INFO] Ollama not installed. Would you like to install it?
    echo Please download from: https://ollama.ai
    echo After installation, run this script again.
    pause
    exit /b 1
) else (
    echo [OK] Ollama is installed
)

:check_python
echo.
echo [2/4] Checking Python installation...
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo [ERROR] Python not found!
    echo Please install Python 3.8+ from: https://www.python.org
    echo Make sure to check "Add Python to PATH" during installation
    pause
    exit /b 1
) else (
    for /f "tokens=2" %%i in ('python --version 2^>^&1') do echo [OK] Found Python %%i
)

:install_packages
echo.
echo [3/4] Installing Python packages...
cd /d "%PROJECT_ROOT%Python"

echo Installing packages from requirements.txt...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo [ERROR] Failed to install packages
    pause
    exit /b 1
) else (
    echo [OK] Packages installed successfully
)

:download_model
echo.
echo [4/4] Downloading Ollama model...
echo This may take a few minutes (downloading ~4GB)...
echo.

ollama pull mistral
if %errorlevel% neq 0 (
    echo [WARNING] Failed to download model. You may need to download it manually.
    echo Run: ollama pull mistral
) else (
    echo [OK] Model downloaded successfully
)

:setup_complete
echo.
echo ========================================
echo   Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Run: start_system.bat
echo 2. Or read: QUICKSTART.md
echo.
pause
