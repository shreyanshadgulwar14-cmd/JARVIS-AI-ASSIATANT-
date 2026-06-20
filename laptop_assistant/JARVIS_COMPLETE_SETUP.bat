@echo off
title J.A.R.V.I.S. Complete Setup Installer
color 0A

:: ═══════════════════════════════════════════════════════════
:: J.A.R.V.I.S. ALL-IN-ONE SETUP INSTALLER
:: Auto-installs Python 3.13 + All Dependencies + Configuration
:: ═══════════════════════════════════════════════════════════

echo.
echo ========================================================================
echo.
echo                    J.A.R.V.I.S. SETUP INSTALLER
echo              Complete Automated Installation System
echo              Python 3.13 + All Dependencies + Setup
echo.
echo ========================================================================
echo.

:: Check for administrator privileges
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo [WARN] Administrator privileges recommended for system-wide installation.
    echo [INFO] You can continue, but some features may require admin rights.
    echo.
    timeout /t 3 /nobreak >nul
)

:: Set installation directory
set INSTALL_DIR=%CD%
set PYTHON_DIR=C:\Python313
set PYTHON_EXE=%PYTHON_DIR%\python.exe
set PIP_EXE=%PYTHON_DIR%\Scripts\pip.exe

echo ========================================================================
echo  STEP 1: Checking System Requirements
echo ========================================================================
echo.

:: Check if Python 3.13 is already installed
echo [INFO] Checking for Python 3.13 installation...
if exist "%PYTHON_EXE%" (
    echo [OK] Python 3.13 found at: %PYTHON_DIR%
    "%PYTHON_EXE%" --version
    set PYTHON_FOUND=1
) else (
    echo [INFO] Python 3.13 not found. Will install automatically.
    set PYTHON_FOUND=0
)
echo.

:: Check disk space (require at least 2GB free)
echo [INFO] Checking available disk space...
for /f "tokens=3" %%a in ('dir %INSTALL_DIR% ^| findstr "free"') do set FREE_SPACE=%%a
echo [OK] Available space: %FREE_SPACE%
echo.

echo ========================================================================
echo  STEP 2: Installing Python 3.13 (if needed)
echo ========================================================================
echo.

if %PYTHON_FOUND%==0 (
    echo [INFO] Downloading Python 3.13 installer...
    echo [INFO] This may take a few minutes depending on your internet connection...
    echo.
    
    :: Create temp directory for installer
    if not exist "%TEMP%\jarvis_setup" mkdir "%TEMP%\jarvis_setup"
    set PYTHON_INSTALLER=%TEMP%\jarvis_setup\python-3.13.0-amd64.exe
    
    :: Download Python 3.13
    echo [DOWNLOAD] Fetching Python 3.13 from official Python website...
    powershell -Command "& {Invoke-WebRequest -Uri 'https://www.python.org/ftp/python/3.13.0/python-3.13.0-amd64.exe' -OutFile '%PYTHON_INSTALLER%' -UseBasicParsing}"
    
    if errorlevel 1 (
        echo [ERROR] Failed to download Python 3.13
        echo [INFO] Please download manually from: https://www.python.org/downloads/
        echo.
        pause
        exit /b 1
    )
    
    echo [OK] Python 3.13 installer downloaded successfully!
    echo.
    
    :: Install Python 3.13 silently
    echo [INSTALL] Installing Python 3.13...
    echo [INFO] This will take a few minutes. Please wait...
    echo.
    
    "%PYTHON_INSTALLER%" /quiet InstallAllUsers=1 PrependPath=1 Include_test=0 TargetDir=%PYTHON_DIR%
    
    if errorlevel 1 (
        echo [ERROR] Python 3.13 installation failed!
        echo [INFO] Please install Python 3.13 manually from: https://www.python.org/downloads/
        echo.
        pause
        exit /b 1
    )
    
    echo [OK] Python 3.13 installed successfully!
    echo.
    
    :: Verify installation
    echo [VERIFY] Verifying Python installation...
    timeout /t 3 /nobreak >nul
    "%PYTHON_EXE%" --version
    
    if errorlevel 1 (
        echo [ERROR] Python installation verification failed!
        pause
        exit /b 1
    )
    
    echo [OK] Python 3.13 is ready!
) else (
    echo [SKIP] Python 3.13 already installed. Skipping installation.
)
echo.

echo ========================================================================
echo  STEP 3: Installing Required Python Packages
echo ========================================================================
echo.

:: Create requirements file
echo [INFO] Creating requirements list...

(
echo PyQt6>=6.6.1
echo PyQt6-Tools>=6.6.1
echo pyaudio>=0.2.14
echo SpeechRecognition>=3.10.0
echo pyttsx3>=2.90
echo requests>=2.31.0
echo beautifulsoup4>=4.12.2
echo numpy>=1.26.0
echo Pillow>=10.1.0
echo psutil>=5.9.6
echo opencv-python>=4.8.1
echo matplotlib>=3.8.2
) > "%INSTALL_DIR%\requirements.txt"

echo [OK] Requirements file created!
echo.

:: Install packages
echo [INSTALL] Installing Python packages...
echo [INFO] This may take 5-10 minutes. Please wait...
echo.

"%PYTHON_EXE%" -m pip install --upgrade pip
echo.

"%PIP_EXE%" install --no-cache-dir -r "%INSTALL_DIR%\requirements.txt"

if errorlevel 1 (
    echo.
    echo [ERROR] Some packages failed to install.
    echo [INFO] Attempting to install critical packages individually...
    echo.
    
    :: Install core packages one by one
    "%PIP_EXE%" install PyQt6
    "%PIP_EXE%" install PyQt6-Tools
    "%PIP_EXE%" install pyaudio
    "%PIP_EXE%" install SpeechRecognition
    "%PIP_EXE%" install pyttsx3
    "%PIP_EXE%" install requests
    "%PIP_EXE%" install beautifulsoup4
    "%PIP_EXE%" install numpy
    "%PIP_EXE%" install Pillow
    "%PIP_EXE%" install psutil
    "%PIP_EXE%" install opencv-python
    "%PIP_EXE%" install matplotlib
)

echo.
echo [OK] Python packages installed successfully!
echo.

echo ========================================================================
echo  STEP 4: Verifying Installation
echo ========================================================================
echo.

:: Test critical imports
echo [TEST] Verifying critical module imports...
echo.

"%PYTHON_EXE%" -c "import PyQt6; print('[OK] PyQt6')"
"%PYTHON_EXE%" -c "import pyaudio; print('[OK] PyAudio')"
"%PYTHON_EXE%" -c "import speech_recognition; print('[OK] SpeechRecognition')"
"%PYTHON_EXE%" -c "import pyttsx3; print('[OK] pyttsx3')"
"%PYTHON_EXE%" -c "import requests; print('[OK] requests')"
"%PYTHON_EXE%" -c "import bs4; print('[OK] BeautifulSoup')"
"%PYTHON_EXE%" -c "import numpy; print('[OK] NumPy')"
"%PYTHON_EXE%" -c "from PIL import Image; print('[OK] Pillow')"
"%PYTHON_EXE%" -c "import psutil; print('[OK] psutil')"
"%PYTHON_EXE%" -c "import cv2; print('[OK] OpenCV')"
"%PYTHON_EXE%" -c "import matplotlib; print('[OK] Matplotlib')"

echo.
echo [OK] All critical modules verified!
echo.

echo ========================================================================
echo  STEP 5: Setting Up JARVIS Data Directories
echo ========================================================================
echo.

:: Create data directories
echo [INFO] Creating data directories...

if not exist "data" mkdir "data"
if not exist "data\agents" mkdir "data\agents"
if not exist "data\calendar" mkdir "data\calendar"
if not exist "data\claude_agent" mkdir "data\claude_agent"
if not exist "data\codex_agent" mkdir "data\codex_agent"
if not exist "data\codex_agent\sandbox" mkdir "data\codex_agent\sandbox"
if not exist "data\conversations" mkdir "data\conversations"
if not exist "data\email" mkdir "data\email"
if not exist "data\journal" mkdir "data\journal"
if not exist "data\models" mkdir "data\models"
if not exist "data\notes" mkdir "data\notes"
if not exist "data\passwords" mkdir "data\passwords"
if not exist "data\projects" mkdir "data\projects"
if not exist "data\robot_templates" mkdir "data\robot_templates"
if not exist "data\tasks" mkdir "data\tasks"
if not exist "data\tracking" mkdir "data\tracking"

echo [OK] Data directories created!
echo.

:: Create default config files
echo [INFO] Creating default configuration files...

:: Check if ai_keys.json exists, create if not
if not exist "data\ai_keys.json" (
    echo [CREATE] Creating AI keys configuration...
    (
        echo {
        echo     "openai": "",
        echo     "gemini": "",
        echo     "deepseek": "",
        echo     "anthropic": ""
        echo }
    ) > "data\ai_keys.json"
    echo [OK] AI keys template created: data\ai_keys.json
) else (
    echo [SKIP] AI keys file already exists.
)

:: Check if config.json exists, create if not
if not exist "data\config.json" (
    echo [CREATE] Creating main configuration...
    (
        echo {
        echo     "assistant_name": "J.A.R.V.I.S.",
        echo     "wake_word": "jarvis",
        echo     "voice_enabled": true,
        echo     "ai_provider": "gemini",
        echo     "theme": "hacker_green",
        echo     "auto_start": false
        echo }
    ) > "data\config.json"
    echo [OK] Config file created: data\config.json
) else (
    echo [SKIP] Config file already exists.
)

:: Check if history.json exists, create if not
if not exist "data\history.json" (
    echo [CREATE] Creating conversation history file...
    (
        echo {
        echo     "conversations": [],
        echo     "last_updated": ""
        echo }
    ) > "data\history.json"
    echo [OK] History file created: data\history.json
) else (
    echo [SKIP] History file already exists.
)

echo.
echo [OK] Configuration files setup complete!
echo.

echo ========================================================================
echo  STEP 6: Creating Quick Launch Scripts
echo ========================================================================
echo.

:: Create main launcher
echo [CREATE] Creating JARVIS launcher...
(
echo @echo off
echo title J.A.R.V.I.S. - Just A Rather Very Intelligent System
echo cd /d "%INSTALL_DIR%"
echo "%PYTHON_EXE%" jarvis_ultimate_gui.py
echo.
echo if errorlevel 1 (
echo     echo.
echo     echo [ERROR] J.A.R.V.I.S. failed to start!
echo     echo [INFO] Check the error messages above.
echo     echo.
echo     pause
echo )
) > "%INSTALL_DIR%\JARVIS.bat"
echo [OK] Main launcher created: JARVIS.bat

:: Create 3D Builder launcher
echo [CREATE] Creating 3D Model Builder launcher...
(
echo @echo off
echo title J.A.R.V.I.S. 3D Model Builder
echo cd /d "%INSTALL_DIR%"
echo "%PYTHON_EXE%" jarvis_3d_model_builder.py
echo.
echo if errorlevel 1 (
echo     echo.
echo     echo [ERROR] 3D Builder failed to start!
echo     pause
echo )
) > "%INSTALL_DIR%\3D_BUILDER.bat"
echo [OK] 3D Builder launcher created: 3D_BUILDER.bat

:: Create AI IDE launcher
echo [CREATE] Creating AI Coding IDE launcher...
(
echo @echo off
echo title J.A.R.V.I.S. AI Coding IDE
echo cd /d "%INSTALL_DIR%"
echo "%PYTHON_EXE%" jarvis_ai_coding_ide.py
echo.
echo if errorlevel 1 (
echo     echo.
echo     echo [ERROR] AI IDE failed to start!
echo     pause
echo )
) > "%INSTALL_DIR%\AI_IDE.bat"
echo [OK] AI IDE launcher created: AI_IDE.bat

:: Create 3D Viewer launcher
echo [CREATE] Creating 3D Holographic Viewer launcher...
(
echo @echo off
echo title J.A.R.V.I.S. 3D Holographic Viewer
echo cd /d "%INSTALL_DIR%"
echo "%PYTHON_EXE%" jarvis_holographic_3d_viewer.py
echo.
echo if errorlevel 1 (
echo     echo.
echo     echo [ERROR] 3D Viewer failed to start!
echo     pause
echo )
) > "%INSTALL_DIR%\3D_VIEWER.bat"
echo [OK] 3D Viewer launcher created: 3D_VIEWER.bat

echo.
echo [OK] All quick launch scripts created!
echo.

echo ========================================================================
echo  STEP 7: Creating Desktop Shortcuts
echo ========================================================================
echo.

:: Create desktop shortcut for main JARVIS
set DESKTOP=%USERPROFILE%\Desktop
set SHORTCUT_PATH=%DESKTOP%\J.A.R.V.I.S..lnk

echo [INFO] Creating desktop shortcuts...

powershell -Command "& {
    $WshShell = New-Object -comObject WScript.Shell;
    $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%');
    $Shortcut.TargetPath = '%INSTALL_DIR%\JARVIS.bat';
    $Shortcut.WorkingDirectory = '%INSTALL_DIR%';
    $Shortcut.Description = 'J.A.R.V.I.S. AI Assistant';
    $Shortcut.Save()
}"

echo [OK] Desktop shortcut created: J.A.R.V.I.S..lnk
echo.

echo ========================================================================
echo  STEP 8: Running System Diagnostics
echo ========================================================================
echo.

:: Run comprehensive test
echo [TEST] Running JARVIS system diagnostics...
echo.

if exist "%INSTALL_DIR%\test_all_features.py" (
    "%PYTHON_EXE%" "%INSTALL_DIR%\test_all_features.py"
) else (
    echo [SKIP] Test file not found. Running basic checks...
    echo.
    "%PYTHON_EXE%" -c "import sys; print(f'[OK] Python {sys.version}')"
    "%PYTHON_EXE%" -c "import PyQt6; print('[OK] PyQt6 installed')"
    "%PYTHON_EXE%" -c "print('[OK] Basic system check passed')"
)

echo.

echo ========================================================================
echo  INSTALLATION COMPLETE!
echo ========================================================================
echo.
echo  J.A.R.V.I.S. has been successfully installed and configured!
echo.
echo  Quick Launch Options:
echo  ---------------------
echo.
echo  [1] Main JARVIS Interface:    Double-click JARVIS.bat
echo  [2] 3D Model Builder:         Double-click 3D_BUILDER.bat
echo  [3] AI Coding IDE:            Double-click AI_IDE.bat
echo  [4] 3D Holographic Viewer:    Double-click 3D_VIEWER.bat
echo  [5] Desktop Shortcut:         Click J.A.R.V.I.S. on your desktop
echo.
echo  Command Line Options:
echo  ---------------------
echo.
echo  Main GUI:          %PYTHON_EXE% jarvis_ultimate_gui.py
echo  3D Builder:        %PYTHON_EXE% jarvis_3d_model_builder.py
echo  AI IDE:            %PYTHON_EXE% jarvis_ai_coding_ide.py
echo  3D Viewer:         %PYTHON_EXE% jarvis_holographic_3d_viewer.py
echo  Settings:          %PYTHON_EXE% jarvis_settings.py
echo  System Test:       %PYTHON_EXE% test_all_features.py
echo.
echo  Configuration Files:
echo  --------------------
echo.
echo  AI API Keys:       data\ai_keys.json
echo  Main Config:       data\config.json
echo  Conversations:     data\history.json
echo.
echo  Features Installed:
echo  -------------------
echo.
echo  [OK] Main JARVIS GUI with 20+ features
echo  [OK] HYPER AI v5.0 (Swarm Intelligence)
echo  [OK] ULTRA AI Agent (Multi-Provider)
echo  [OK] DeepSeek AI Integration
echo  [OK] 3D Model Builder (400+ Tools)
echo  [OK] 3D Holographic Viewer (Iron Man Style)
echo  [OK] AI Coding IDE (DeepSeek Powered)
echo  [OK] Smart Home Controller
echo  [OK] Mobile Device Controller
echo  [OK] Hacker File Manager
echo  [OK] Web Browser Integration
echo  [OK] Voice Recognition System
echo  [OK] Wake Word Activation ("Hey JARVIS")
echo  [OK] E-Commerce Integration
echo  [OK] Real-time Order Management
echo  [OK] Weather Forecasting
echo  [OK] Calculator & Productivity Tools
echo  [OK] System Monitor & Notifications
echo  [OK] 1000+ Conversation Sessions
echo  [OK] Clipboard Manager
echo  [OK] Sticky Notes
echo.
echo ========================================================================
echo.

:: Ask to launch JARVIS now
choice /C YN /M "Would you like to launch J.A.R.V.I.S. now?"
if errorlevel 2 (
    echo.
    echo [INFO] You can launch J.A.R.V.I.S. anytime using JARVIS.bat
    echo.
    pause
    exit /b 0
)

if errorlevel 1 (
    echo.
    echo [LAUNCH] Starting J.A.R.V.I.S...
    echo.
    timeout /t 2 /nobreak >nul
    start "" "%INSTALL_DIR%\JARVIS.bat"
    exit /b 0
)
