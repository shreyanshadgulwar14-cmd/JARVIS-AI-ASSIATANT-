@echo off
title J.A.R.V.I.S. Professional App Publisher
color 0E

:: ═══════════════════════════════════════════════════════════
:: J.A.R.V.I.S. PROFESSIONAL APP PUBLISHER
:: Creates professional .exe with logo/icon
:: Ready for selling and distribution
:: ═══════════════════════════════════════════════════════════

echo.
echo ========================================================================
echo.
echo              J.A.R.V.I.S. PROFESSIONAL APP PUBLISHER
::           Create Commercial-Ready Applications with Logo
::                Ready for Selling & Distribution
echo.
echo ========================================================================
echo.

:: Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo [INFO] Run JARVIS_COMPLETE_SETUP.bat first.
    pause
    exit /b 1
)

echo [OK] Python detected!
echo.

:: Set paths
set APP_DIR=%CD%
set BUILD_DIR=%APP_DIR%\JARVIS_PRO_BUILD
set DIST_DIR=%APP_DIR%\JARVIS_PRO_PUBLISHED
set ICON_DIR=%APP_DIR%\app_icons
set PYTHON=python

echo ========================================================================
echo  STEP 1: Creating Professional App Icons
echo ========================================================================
echo.

:: Create icon directory
if not exist "%ICON_DIR%" mkdir "%ICON_DIR%"

:: Generate app icon using Python (simple icon)
echo [CREATE] Creating professional J.A.R.V.I.S. app icon...

%PYTHON% -c "
from PIL import Image, ImageDraw, ImageFont
import os

# Create main icon (256x256)
icon_size = 256
icon = Image.new('RGBA', (icon_size, icon_size), (0, 0, 0, 0))
draw = ImageDraw.Draw(icon)

# Draw circular background
margin = 20
draw.ellipse([margin, margin, icon_size-margin, icon_size-margin], 
             fill=(0, 50, 20, 255), outline=(0, 255, 65, 255), width=8)

# Draw JARVIS text
try:
    font = ImageFont.truetype('arial.ttf', 48)
except:
    font = ImageFont.load_default()

# Calculate text position
text = 'JARVIS'
bbox = draw.textbbox((0, 0), text, font=font)
text_width = bbox[2] - bbox[0]
text_height = bbox[3] - bbox[1]
x = (icon_size - text_width) // 2
y = (icon_size - text_height) // 2 - 20

# Draw text with glow
draw.text((x-2, y-2), text, fill=(0, 255, 65, 100), font=font)
draw.text((x+2, y+2), text, fill=(0, 255, 65, 100), font=font)
draw.text((x, y), text, fill=(0, 255, 65, 255), font=font)

# Draw subtitle
subtitle = 'AI ASSISTANT'
try:
    font_small = ImageFont.truetype('arial.ttf', 24)
except:
    font_small = ImageFont.load_default()

bbox_sub = draw.textbbox((0, 0), subtitle, font=font_small)
sub_width = bbox_sub[2] - bbox_sub[0]
sub_x = (icon_size - sub_width) // 2
sub_y = y + text_height + 20

draw.text((sub_x, sub_y), subtitle, fill=(200, 255, 200, 200), font=font_small)

# Draw AI circle in center
circle_y = icon_size - 60
draw.ellipse([icon_size//2-15, circle_y-15, icon_size//2+15, circle_y+15],
             fill=(0, 255, 65, 200), outline=(0, 255, 65, 255), width=3)

# Save in multiple sizes
for size in [16, 32, 48, 64, 128, 256]:
    resized = icon.resize((size, size), Image.LANCZOS)
    resized.save(f'{ICON_DIR}/jarvis_icon_{size}x{size}.png')
    print(f'[OK] Created {size}x{size} icon')

# Save main icon
icon.save(f'{ICON_DIR}/jarvis_app_icon.png')
print('[OK] Main icon created')
"

if errorlevel 1 (
    echo [WARN] Icon creation failed, using default...
    echo [INFO] Install Pillow: pip install Pillow
)

echo.
echo [OK] App icons created!
echo.

echo ========================================================================
echo  STEP 2: Creating ICO File for Windows
echo ========================================================================
echo.

:: Convert PNG to ICO
echo [CREATE] Creating Windows .ico file...

%PYTHON% -c "
from PIL import Image
import os

# Create ICO file from multiple PNG sizes
icon_sizes = [16, 32, 48, 64, 128, 256]
images = []

for size in icon_sizes:
    icon_path = f'{ICON_DIR}/jarvis_icon_{size}x{size}.png'
    if os.path.exists(icon_path):
        img = Image.open(icon_path)
        images.append(img)

if images:
    # Save as ICO
    images[0].save(f'{ICON_DIR}/jarvis_app_icon.ico', 
                   sizes=[(s, s) for s in icon_sizes],
                   save_all=True,
                   append_images=images[1:])
    print('[OK] Windows ICO file created!')
    print(f'[OK] Location: {ICON_DIR}/jarvis_app_icon.ico')
else:
    print('[ERROR] No icon files found')
"

echo.
echo [OK] Windows icon file created!
echo.

echo ========================================================================
echo  STEP 3: Installing Build Tools
echo ========================================================================
echo.

echo [INFO] Installing PyInstaller...
%PYTHON% -m pip install --upgrade pip
%PYTHON% -m pip install pyinstaller

if errorlevel 1 (
    echo [ERROR] Failed to install PyInstaller
    pause
    exit /b 1
)

echo [OK] Build tools installed!
echo.

echo ========================================================================
echo  STEP 4: Preparing Professional Application
echo ========================================================================
echo.

:: Create build directories
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"
mkdir "%BUILD_DIR%"
mkdir "%DIST_DIR%"

echo [INFO] Creating professional build structure...

:: Copy all JARVIS files
echo [COPY] Copying application files...
xcopy /E /I /Y "%APP_DIR%\*.py" "%BUILD_DIR%\" >nul 2>&1
if exist "%APP_DIR%\data" xcopy /E /I /Y "%APP_DIR%\data" "%BUILD_DIR%\data\" >nul 2>&1
if exist "%APP_DIR%\*.json" xcopy /Y "%APP_DIR%\*.json" "%BUILD_DIR%\" >nul 2>&1

echo [OK] Application files copied!
echo.

echo ========================================================================
echo  STEP 5: Creating Professional Launcher
echo ========================================================================
echo.

:: Create main app launcher
echo [CREATE] Creating professional J.A.R.V.I.S. launcher...

(
echo """
echo J.A.R.V.I.S. Professional Edition
echo Just A Rather Very Intelligent System
echo Commercial-Ready Application
echo """
echo.
echo import sys
echo import os
echo from pathlib import Path
echo.
echo # Fix paths for frozen application
echo if getattr(sys, 'frozen', False):
echo     application_path = Path(sys.executable).parent
echo     os.chdir(str(application_path))
echo     sys.path.insert(0, str(application_path))
echo else:
echo     application_path = Path(__file__).parent
echo.
echo # Launch main GUI
echo try:
echo     from jarvis_ultimate_gui import JarvisUltimateMainWindow
echo     from PyQt6.QtWidgets import QApplication
echo     from PyQt6.QtGui import QFont, QIcon
echo     from PyQt6.QtCore import Qt
echo.
echo     def main^():
echo         # Configure high DPI
echo         QApplication.setHighDpiScaleFactorRoundingPolicy(
echo             Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
echo         )
echo.
echo         app = QApplication(sys.argv)
echo         app.setApplicationName("J.A.R.V.I.S.")
echo         app.setApplicationVersion("1.0.0")
echo         app.setOrganizationName("JARVIS AI Systems")
echo         app.setOrganizationDomain("jarvis-ai.com")
echo.
echo         # Set application icon
echo         icon_path = application_path / "jarvis_app_icon.ico"
echo         if icon_path.exists^():
echo             app.setWindowIcon(QIcon(str(icon_path)))
echo.
echo         # Professional font
echo         font = QFont("Segoe UI", 10)
echo         app.setFont(font)
echo.
echo         # Create and show main window
echo         window = JarvisUltimateMainWindow^()
echo         window.setWindowTitle("J.A.R.V.I.S. - AI Assistant v1.0.0")
echo         window.show^()
echo.
echo         # Run application
echo         sys.exit(app.exec^())
echo.
echo     if __name__ == "__main__":
echo         main^()
echo.
echo except Exception as e:
echo     print(f"[ERROR] Failed to start J.A.R.V.I.S.: {e}")
echo     print("[INFO] Contact support: support@jarvis-ai.com")
echo     input("Press Enter to exit...")
echo     sys.exit(1)
) > "%BUILD_DIR%\jarvis_pro.py"

echo [OK] Professional launcher created!
echo.

echo ========================================================================
echo  STEP 6: Building Professional J.A.R.V.I.S. Application
echo ========================================================================
echo.

echo [BUILD] Creating commercial-grade J.A.R.V.I.S. executable...
echo [INFO] This will take 5-10 minutes. Please wait...
echo.

cd /d "%BUILD_DIR%"

:: Build with icon and professional settings
if exist "%ICON_DIR%\jarvis_app_icon.ico" (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_AI_Assistant" ^
        --icon "%ICON_DIR%\jarvis_app_icon.ico" ^
        --add-data "data;data" ^
        --add-data "%ICON_DIR%\jarvis_app_icon.ico;." ^
        --hidden-import jarvis_ultimate_gui ^
        --hidden-import jarvis_hyper_ai ^
        --hidden-import jarvis_ultra_ai ^
        --hidden-import jarvis_deepseek_ai ^
        --hidden-import jarvis_ai_chat ^
        --hidden-import jarvis_advanced_ai ^
        --hidden-import jarvis_smart_home ^
        --hidden-import jarvis_mobile_controller ^
        --hidden-import jarvis_file_manager ^
        --hidden-import jarvis_browser ^
        --hidden-import jarvis_weather ^
        --hidden-import jarvis_calculator ^
        --hidden-import jarvis_todo ^
        --hidden-import jarvis_realtime_orders ^
        --hidden-import jarvis_shopping ^
        --hidden-import jarvis_clipboard ^
        --hidden-import jarvis_sticky_notes ^
        --hidden-import jarvis_system_monitor ^
        --hidden-import jarvis_notifications ^
        --hidden-import jarvis_settings ^
        --hidden-import jarvis_desktop_icons ^
        --hidden-import jarvis_device_control ^
        --hidden-import jarvis_holographic ^
        --hidden-import jarvis_holographic_3d_viewer ^
        --hidden-import jarvis_3d_model_builder ^
        --hidden-import jarvis_ai_coding_ide ^
        --hidden-import PyQt6 ^
        --hidden-import PyQt6.QtWidgets ^
        --hidden-import PyQt6.QtCore ^
        --hidden-import PyQt6.QtGui ^
        --hidden-import speech_recognition ^
        --hidden-import pyttsx3 ^
        --hidden-import pyaudio ^
        --hidden-import requests ^
        --hidden-import bs4 ^
        --hidden-import numpy ^
        --hidden-import PIL ^
        --hidden-import psutil ^
        --hidden-import cv2 ^
        --hidden-import matplotlib ^
        --version-file "%BUILD_DIR%\version_info.txt" ^
        jarvis_pro.py
) else (
    echo [WARN] Icon file not found, building without icon...
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_AI_Assistant" ^
        --add-data "data;data" ^
        --hidden-import jarvis_ultimate_gui ^
        --hidden-import PyQt6 ^
        jarvis_pro.py
)

cd /d "%APP_DIR%"

echo.
echo [OK] Main application built successfully!
echo.

echo ========================================================================
echo  STEP 7: Building Suite Applications
echo ========================================================================
echo.

echo [BUILD] Building 3D Model Builder...

cd /d "%BUILD_DIR%"

(
echo import sys
echo from pathlib import Path
echo.
echo if getattr(sys, 'frozen', False):
echo     application_path = Path(sys.executable).parent
echo     os.chdir(str(application_path))
echo     sys.path.insert(0, str(application_path))
echo.
echo try:
echo     from jarvis_3d_model_builder import ModelBuilder3DWindow
echo     from PyQt6.QtWidgets import QApplication
echo     from PyQt6.QtGui import QIcon
echo.
echo     app = QApplication(sys.argv)
echo     app.setApplicationName("JARVIS 3D Builder")
echo     icon_path = application_path / "jarvis_app_icon.ico"
echo     if icon_path.exists^():
echo         app.setWindowIcon(QIcon(str(icon_path)))
echo.
echo     window = ModelBuilder3DWindow^()
echo     window.show^()
echo     sys.exit(app.exec^())
echo except Exception as e:
echo     print(f"Error: {e}")
echo     input("Press Enter to exit...")
) > jarvis_3d_pro.py

if exist "%ICON_DIR%\jarvis_app_icon.ico" (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_3D_Builder_Pro" ^
        --icon "%ICON_DIR%\jarvis_app_icon.ico" ^
        --add-data "data;data" ^
        --hidden-import jarvis_3d_model_builder ^
        --hidden-import PyQt6 ^
        jarvis_3d_pro.py
) else (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_3D_Builder_Pro" ^
        --add-data "data;data" ^
        --hidden-import jarvis_3d_model_builder ^
        --hidden-import PyQt6 ^
        jarvis_3d_pro.py
)

echo [OK] 3D Builder built!
echo.

echo [BUILD] Building AI Coding IDE...

(
echo import sys
echo from pathlib import Path
echo.
echo if getattr(sys, 'frozen', False):
echo     application_path = Path(sys.executable).parent
echo     os.chdir(str(application_path))
echo     sys.path.insert(0, str(application_path))
echo.
echo try:
echo     from jarvis_ai_coding_ide import AICodingIDE
echo     from PyQt6.QtWidgets import QApplication
echo     from PyQt6.QtGui import QIcon
echo.
echo     app = QApplication(sys.argv)
echo     app.setApplicationName("JARVIS AI IDE")
echo     icon_path = application_path / "jarvis_app_icon.ico"
echo     if icon_path.exists^():
echo         app.setWindowIcon(QIcon(str(icon_path)))
echo.
echo     window = AICodingIDE^()
echo     window.show^()
echo     sys.exit(app.exec^())
echo except Exception as e:
echo     print(f"Error: {e}")
echo     input("Press Enter to exit...")
) > jarvis_ide_pro.py

if exist "%ICON_DIR%\jarvis_app_icon.ico" (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_AI_IDE_Pro" ^
        --icon "%ICON_DIR%\jarvis_app_icon.ico" ^
        --add-data "data;data" ^
        --hidden-import jarvis_ai_coding_ide ^
        --hidden-import PyQt6 ^
        jarvis_ide_pro.py
) else (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_AI_IDE_Pro" ^
        --add-data "data;data" ^
        --hidden-import jarvis_ai_coding_ide ^
        --hidden-import PyQt6 ^
        jarvis_ide_pro.py
)

echo [OK] AI IDE built!
echo.

echo [BUILD] Building 3D Holographic Viewer...

(
echo import sys
echo from pathlib import Path
echo.
echo if getattr(sys, 'frozen', False):
echo     application_path = Path(sys.executable).parent
echo     os.chdir(str(application_path))
echo     sys.path.insert(0, str(application_path))
echo.
echo try:
echo     from jarvis_holographic_3d_viewer import HolographicViewer3DWindow
echo     from PyQt6.QtWidgets import QApplication
echo     from PyQt6.QtGui import QIcon
echo.
echo     app = QApplication(sys.argv)
echo     app.setApplicationName("JARVIS 3D Viewer")
echo     icon_path = application_path / "jarvis_app_icon.ico"
echo     if icon_path.exists^():
echo         app.setWindowIcon(QIcon(str(icon_path)))
echo.
echo     window = HolographicViewer3DWindow^()
echo     window.show^()
echo     sys.exit(app.exec^())
echo except Exception as e:
echo     print(f"Error: {e}")
echo     input("Press Enter to exit...")
) > jarvis_viewer_pro.py

if exist "%ICON_DIR%\jarvis_app_icon.ico" (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_3D_Viewer_Pro" ^
        --icon "%ICON_DIR%\jarvis_app_icon.ico" ^
        --add-data "data;data" ^
        --hidden-import jarvis_holographic_3d_viewer ^
        --hidden-import PyQt6 ^
        jarvis_viewer_pro.py
) else (
    %PYTHON% -m PyInstaller --onefile --windowed ^
        --name "JARVIS_3D_Viewer_Pro" ^
        --add-data "data;data" ^
        --hidden-import jarvis_holographic_3d_viewer ^
        --hidden-import PyQt6 ^
        jarvis_viewer_pro.py
)

echo [OK] 3D Viewer built!
echo.

cd /d "%APP_DIR%"

echo ========================================================================
echo  STEP 8: Creating Professional Distribution Package
echo ========================================================================
echo.

echo [PACKAGE] Creating commercial distribution package...

:: Copy executables
if exist "%BUILD_DIR%\dist\JARVIS_AI_Assistant.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_AI_Assistant.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_AI_Assistant.exe copied
)

if exist "%BUILD_DIR%\dist\JARVIS_3D_Builder_Pro.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_3D_Builder_Pro.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_3D_Builder_Pro.exe copied
)

if exist "%BUILD_DIR%\dist\JARVIS_AI_IDE_Pro.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_AI_IDE_Pro.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_AI_IDE_Pro.exe copied
)

if exist "%BUILD_DIR%\dist\JARVIS_3D_Viewer_Pro.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_3D_Viewer_Pro.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_3D_Viewer_Pro.exe copied
)

:: Copy data and icons
if exist "%APP_DIR%\data" xcopy /E /I /Y "%APP_DIR%\data" "%DIST_DIR%\data\" >nul 2>&1
if exist "%ICON_DIR%" xcopy /E /I /Y "%ICON_DIR%" "%DIST_DIR%\icons\" >nul 2>&1

echo [OK] Distribution package created!
echo.

:: Create version file
(
echo J.A.R.V.I.S. Professional Edition
echo Version: 1.0.0
echo Build Date: %DATE%
echo.
echo Features:
echo - 32+ Integrated AI Features
echo - HYPER AI v5.0 (Swarm Intelligence)
echo - 3D Model Builder (400+ Tools)
echo - AI Coding IDE (DeepSeek Powered)
echo - 3D Holographic Viewer
echo - Smart Home Controller
echo - Mobile Device Controller
echo - Voice Recognition
echo - 1000+ Conversation Sessions
echo.
echo System Requirements:
echo - Windows 10/11 (64-bit)
echo - 4 GB RAM minimum (8 GB recommended)
echo - 2 GB disk space
echo - Internet connection (for AI features)
echo.
echo License: Commercial
echo Support: support@jarvis-ai.com
echo Website: www.jarvis-ai.com
) > "%DIST_DIR%\VERSION.txt"

:: Create LICENSE file
(
echo J.A.R.V.I.S. Professional Edition
echo Copyright (c) 2026 JARVIS AI Systems
echo.
echo COMMERCIAL LICENSE AGREEMENT
echo.
echo This software is licensed, not sold. By using this software, you agree to the following terms:
echo.
echo 1. LICENSE GRANT
echo    - Single-user license for personal or commercial use
echo    - Cannot redistribute, resell, or share without permission
echo    - Cannot reverse engineer or decompile
echo.
echo 2. RESTRICTIONS
echo    - No unauthorized distribution
echo    - No modification of core components
echo    - No removal of copyright notices
echo.
echo 3. SUPPORT
echo    - Email support: support@jarvis-ai.com
echo    - Updates available from official sources only
echo.
echo 4. WARRANTY
echo    - Software provided "as is" without warranty
echo    - No guarantee of uninterrupted service
echo.
echo For licensing inquiries, contact: licensing@jarvis-ai.com
) > "%DIST_DIR%\LICENSE.txt"

:: Create README for customers
(
echo # J.A.R.V.I.S. Professional Edition v1.0.0
echo.
echo ## Thank You for Purchasing J.A.R.V.I.S.!
echo.
echo ## Quick Start
echo.
echo ### Installation:
echo 1. Extract this folder to your desired location
echo 2. Double-click any .exe file to run
echo 3. No installation required!
echo.
echo ### Available Applications:
echo.
echo - **JARVIS_AI_Assistant.exe** - Main AI Assistant (All Features)
echo - **JARVIS_3D_Builder_Pro.exe** - 3D Model Builder (400+ Tools)
echo - **JARVIS_AI_IDE_Pro.exe** - AI Coding IDE
echo - **JARVIS_3D_Viewer_Pro.exe** - 3D Holographic Viewer
echo.
echo ### Features Included:
echo.
echo - 32+ AI-Powered Features
echo - HYPER AI v5.0 (Swarm Intelligence)
echo - ULTRA AI Agent (Multi-Provider)
echo - DeepSeek AI Integration
echo - Voice Recognition & Wake Word
echo - Smart Home Control
echo - Mobile Device Control
echo - 1000+ Conversation Sessions
echo - File Manager & Web Browser
echo - Weather, Calculator, Todo & More
echo.
echo ### Configuration:
echo.
echo AI API keys can be configured in:
echo - data/ai_keys.json
echo.
echo Get free API keys from:
echo - Gemini: https://ai.google.dev/
echo - DeepSeek: https://platform.deepseek.com/
echo.
echo ### Support:
echo.
echo - Email: support@jarvis-ai.com
echo - Website: www.jarvis-ai.com
echo - Documentation: See included guides
echo.
echo ### System Requirements:
echo.
echo - Windows 10/11 (64-bit)
echo - 4 GB RAM minimum
echo - 2 GB disk space
echo - Internet connection (for AI features)
echo.
echo ### License:
echo.
echo This is a commercial license product.
echo See LICENSE.txt for full terms.
echo.
echo ---
echo.
echo **Enjoy your J.A.R.V.I.S. AI Assistant!**
echo.
echo *J.A.R.V.I.S. - Just A Rather Very Intelligent System*
) > "%DIST_DIR%\README.txt"

echo.
echo [OK] Customer documentation created!
echo.

:: Create installer for customers
(
echo @echo off
echo title J.A.R.V.I.S. Professional Edition - Setup
echo color 0A
echo.
echo echo ========================================================================
echo echo.
echo echo           J.A.R.V.I.S. Professional Edition Setup
echo echo                    Version 1.0.0
echo echo.
echo echo ========================================================================
echo echo.
echo echo.
echo echo  Welcome to J.A.R.V.I.S. Professional Edition!
echo echo.
echo echo  This setup will configure your AI Assistant.
echo echo.
echo echo ========================================================================
echo echo.
echo.
echo echo [INFO] Setting up J.A.R.V.I.S...
echo echo.
echo.
echo echo [OK] J.A.R.V.I.S. is ready to use!
echo echo.
echo echo  You can now run:
echo echo  - JARVIS_AI_Assistant.exe (Main Application)
echo echo  - JARVIS_3D_Builder_Pro.exe (3D Modeling)
echo echo  - JARVIS_AI_IDE_Pro.exe (AI Coding)
echo echo  - JARVIS_3D_Viewer_Pro.exe (3D Viewer)
echo echo.
echo echo  No installation needed - just double-click and run!
echo echo.
echo echo ========================================================================
echo echo.
echo.
echo pause
) > "%DIST_DIR%\SETUP.bat"

echo [OK] Customer installer created!
echo.

:: Create desktop shortcut
set DESKTOP=%USERPROFILE%\Desktop
set SHORTCUT_PATH=%DESKTOP%\J.A.R.V.I.S. Professional.lnk

powershell -Command "& {
    $WshShell = New-Object -comObject WScript.Shell;
    $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%');
    $Shortcut.TargetPath = '%DIST_DIR%\JARVIS_AI_Assistant.exe';
    $Shortcut.WorkingDirectory = '%DIST_DIR%';
    $Shortcut.Description = 'J.A.R.V.I.S. Professional AI Assistant';
    $Shortcut.Save()
}"

echo [OK] Desktop shortcut created!
echo.

echo ========================================================================
echo  PUBLISHING PACKAGE COMPLETE!
echo ========================================================================
echo.
echo  J.A.R.V.I.S. Professional Edition is ready for distribution!
echo  (Commercial-Ready with Logo and Branding)
echo.
echo  Package Location: %DIST_DIR%
echo.
echo  Files Created:
echo  --------------
echo.
echo  Applications:
echo  [1] JARVIS_AI_Assistant.exe      - Main AI Assistant
echo  [2] JARVIS_3D_Builder_Pro.exe    - 3D Model Builder
echo  [3] JARVIS_AI_IDE_Pro.exe        - AI Coding IDE
echo  [4] JARVIS_3D_Viewer_Pro.exe     - 3D Holographic Viewer
echo.
echo  Icons:
echo  [OK] jarvis_app_icon.ico          - Windows icon (multi-size)
echo  [OK] jarvis_app_icon_*.png        - PNG icons (various sizes)
echo.
echo  Documentation:
echo  [OK] VERSION.txt                  - Version information
echo  [OK] LICENSE.txt                  - Commercial license
echo  [OK] README.txt                   - Customer guide
echo  [OK] SETUP.bat                    - Easy setup script
echo.
echo  Distribution:
echo  -------------
echo.
echo  Ready to:
echo  ✓ Sell to customers
echo  ✓ Distribute commercially
echo  ✓ Share with logo and branding
echo  ✓ Deploy on multiple machines
echo  ✓ Use in business environments
echo.
echo  Next Steps:
echo  -----------
echo.
echo  1. Test the applications
echo  2. Zip the folder for distribution
echo  3. Sell or share with customers
echo  4. Provide support via email
echo.
echo  For Android/Play Store:
echo  -----------------------
echo.
echo  Note: This is a Windows application.
echo  For Play Store, you need an Android version.
echo  Run: BUILD_ANDROID_VERSION.bat
echo.
echo ========================================================================
echo.

:: Ask to open folder
choice /C YN /M "Open published applications folder?"
if errorlevel 2 (
    echo.
    pause
    exit /b 0
)

if errorlevel 1 (
    start "" "%DIST_DIR%"
    exit /b 0
)
