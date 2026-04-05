@echo off
title Un1fy AI Content Repurposer - Setup
echo ========================================
echo   Un1fy AI Content Repurposer
echo   Windows Installer
echo ========================================
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python is not installed!
    echo Please install Python 3.8+ from https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [OK] Python detected
echo.

echo Installing dependencies...
pip install Flask requests python-dotenv gunicorn
echo.

echo ========================================
echo   Installation Complete!
echo ========================================
echo.
echo To start the application:
echo   python app.py
echo.
echo Then open: http://localhost:5002
echo.
pause
