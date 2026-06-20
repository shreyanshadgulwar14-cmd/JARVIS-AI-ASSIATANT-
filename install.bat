@echo off
title J.A.R.V.I.S. Installer
color 0B
mode con: cols=60 lines=30
echo.
echo  ==========================================
echo     J.A.R.V.I.S. - Installation
echo  ==========================================
echo.
echo  [1/4] Installing core packages...
pip install psutil pyautogui --quiet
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
pip install qrcode[pil] Pillow pyperclip --quiet
echo  [OK] Extras installed
echo.
echo  ==========================================
echo  For microphone support, also run:
echo    pip install pyaudio
echo    (or: pip install pipwin ^&^& pipwin install pyaudio)
echo  ==========================================
echo.
echo  Installation complete!
echo  Run: assistant.bat to start J.A.R.V.I.S.
echo.
pause
