@echo off
title Jarvis Setup
echo ==========================================
echo      JARVIS AI - INITIAL SETUP
echo ==========================================
echo.

echo [1/3] Checking for Python...
python --version
if %errorlevel% neq 0 (
    echo Python is not installed or not in PATH. Please install Python 3.10+.
    pause
    exit
)

echo.
echo [2/3] Installing Dependencies...
pip install -r requirements.txt

echo.
echo [3/3] Checking Ollama Models...
echo Please ensure you have run: 
echo "ollama pull llama3.2"
echo "ollama pull deepseek-r1"
echo "ollama pull moondream"
echo.

echo Setup Complete! You can now run 'run.bat' or 'python main.py'.
pause
