@echo off
REM AETHER Quick Start Script for Windows

echo ======================================
echo AETHER v1.0 "Stylus" - Quick Start
echo ======================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python is not installed or not in PATH
    echo Please install Python 3.10 or higher from python.org
    pause
    exit /b 1
)

echo [1/4] Checking Python version...
python --version

echo.
echo [2/4] Installing dependencies...
pip install -r requirements.txt

echo.
echo [3/4] Checking configuration...
if not exist .env (
    echo [WARN] No .env file found
    echo Creating .env from template...
    copy .env.example .env
    echo.
    echo ========================================
    echo IMPORTANT: Please edit .env file and add your OpenRouter API key
    echo Get your key at: https://openrouter.ai/keys
    echo ========================================
    echo.
    pause
) else (
    echo [OK] .env file exists
)

echo.
echo [4/4] Starting AETHER server...
echo.
echo ========================================
echo Server will start at: http://localhost:8000
echo Press Ctrl+C to stop the server
echo ========================================
echo.

python -m uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
