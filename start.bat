@echo off
title SentinelAI - Cyber Defense Platform
echo ===============================================================================
echo Starting SentinelAI Autonomous Cyber Defense Platform...
echo ===============================================================================
cd /d "%~dp0"
if exist "venv\Scripts\python.exe" (
    call venv\Scripts\activate.bat
    python run_platform.py
) else (
    echo [ERROR] Virtual environment not found at .\venv
    pause
)
