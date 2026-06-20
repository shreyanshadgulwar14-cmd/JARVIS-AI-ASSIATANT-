@echo off
title J.A.R.V.I.S. ULTIMATE Installer
color 0B
mode con: cols=60 lines=30
echo.
echo  ==========================================
echo     J.A.R.V.I.S. ULTIMATE - Installation
echo  ==========================================
echo.
echo  [1/4] Installing core packages...
pip install psutil pyautogui Pillow --quiet
echo  [OK] Core packages installed
echo.
echo  [2/4] Installing voice packages...
pip install pyttsx3 SpeechRecognition --quiet
echo  [OK] Voice packages installed
echo.
echo  [3/4] Installing system control...
pip install pycaw comtypes --quiet
echo  [OK] System control installed
echo.
echo  [4/4] Installing extras...
pip install qrcode[pil] pyperclip --quiet
echo  [OK] Extras installed
echo.
echo  ==========================================
echo  Installation complete!
echo  Run: jarvis_ultimate.bat to start
echo  ==========================================
echo.
pause
