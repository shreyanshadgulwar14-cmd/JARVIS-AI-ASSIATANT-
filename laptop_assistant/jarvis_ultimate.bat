@echo off
title J.A.R.V.I.S. ULTIMATE
color 0B
chcp 65001 >nul
echo Starting J.A.R.V.I.S. Ultimate GUI...
REM Use Python 3.13 (has PyAudio for voice recognition)
py -3.13 "%~dp0jarvis_ultimate_gui.py"
if %errorlevel% neq 0 (
    echo GUI failed, trying with default python...
    python "%~dp0jarvis_ultimate_gui.py"
)
if %errorlevel% neq 0 (
    echo GUI failed, falling back to terminal mode...
    py -3.13 "%~dp0jarvis_ultimate.py" --fast
)
pause
