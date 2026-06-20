@echo off
title J.A.R.V.I.S. - Just A Rather Very Intelligent System
cd /d "%~dp0"
py -3.13 jarvis_ultimate_gui.py
if errorlevel 1 (
    echo.
    echo [ERROR] J.A.R.V.I.S. failed to start!
    echo [INFO] Check the error messages above.
    echo.
    pause
)
