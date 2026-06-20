@echo off
title J.A.R.V.I.S. FILE MANAGER
color 0A
chcp 65001 >nul
echo Starting J.A.R.V.I.S. Hacker File Manager...
REM Use Python 3.13 (has all dependencies)
py -3.13 "%~dp0jarvis_file_manager.py"
if %errorlevel% neq 0 (
    echo Trying with default python...
    python "%~dp0jarvis_file_manager.py"
)
pause
