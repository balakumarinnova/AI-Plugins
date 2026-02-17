@echo off
REM =============================================================
REM AI Plugins - Environment Setup Script (Windows)
REM =============================================================
REM This script creates a Python virtual environment and installs
REM ALL dependencies for ALL services in one go.
REM
REM Usage:   setup_env.bat
REM =============================================================

echo.
echo ══════════════════════════════════════════════════
echo    AI Plugins - Environment Setup
echo ══════════════════════════════════════════════════
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed or not in PATH.
    echo         Please install Python 3.10+ from https://python.org
    pause
    exit /b 1
)

REM Create virtual environment if it doesn't exist
if not exist "venv" (
    echo [1/3] Creating virtual environment...
    python -m venv venv
    echo       Done.
) else (
    echo [1/3] Virtual environment already exists. Skipping creation.
)

REM Activate virtual environment
echo [2/3] Activating virtual environment...
call venv\Scripts\activate.bat

REM Install all dependencies
echo [3/3] Installing all dependencies (this may take a few minutes)...
pip install --upgrade pip >nul 2>&1
pip install -r requirements.txt

echo.
echo ══════════════════════════════════════════════════
echo    Setup Complete!
echo ══════════════════════════════════════════════════
echo.
echo    Virtual environment: venv\
echo    To activate manually: venv\Scripts\activate
echo    To start all services: start_all.bat
echo.

REM Create .env from example if it doesn't exist
if not exist ".env" (
    if exist ".env.example" (
        copy .env.example .env >nul
        echo    [NOTE] Created .env from .env.example
        echo           Please edit .env with your actual API keys.
        echo.
    )
)

pause
