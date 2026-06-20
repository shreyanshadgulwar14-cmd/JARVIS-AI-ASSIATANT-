@echo off
title J.A.R.V.I.S.
color 0B
mode con: cols=70 lines=40
echo.
echo  Initializing J.A.R.V.I.S...
echo.
py -3.13 "%~dp0assistant.py"
pause
