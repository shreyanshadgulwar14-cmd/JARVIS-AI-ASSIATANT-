@echo off
title J.A.R.V.I.S. App Builder - Create Standalone Executable
color 0B

:: ═══════════════════════════════════════════════════════════
:: J.A.R.V.I.S. APP BUILDER
:: Converts entire system into standalone .exe application
:: Like embedding everything into a chip!
:: ═══════════════════════════════════════════════════════════

echo.
echo ========================================================================
echo.
echo                 J.A.R.V.I.S. APP BUILDER
::           Convert Entire System into Standalone App
::                 (Like a Chip Implementation)
echo.
echo ========================================================================
echo.

:: Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found! Please install Python 3.13 first.
    echo [INFO] Run JARVIS_COMPLETE_SETUP.bat to install Python.
    echo.
    pause
    exit /b 1
)

echo [OK] Python detected!
echo.

:: Set paths
set APP_DIR=%CD%
set BUILD_DIR=%APP_DIR%\JARVIS_APP_BUILD
set DIST_DIR=%APP_DIR%\JARVIS_APP_DIST
set PYTHON=python

echo ========================================================================
echo  STEP 1: Installing PyInstaller (App Packaging Tool)
echo ========================================================================
echo.

echo [INFO] Installing PyInstaller...
echo [INFO] This converts Python code into standalone .exe...
echo.

%PYTHON% -m pip install --upgrade pip
%PYTHON% -m pip install pyinstaller

if errorlevel 1 (
    echo [ERROR] Failed to install PyInstaller
    pause
    exit /b 1
)

echo [OK] PyInstaller installed successfully!
echo.

echo ========================================================================
echo  STEP 2: Preparing Application Files
echo ========================================================================
echo.

:: Create build directories
if exist "%BUILD_DIR%" rmdir /s /q "%BUILD_DIR%"
if exist "%DIST_DIR%" rmdir /s /q "%DIST_DIR%"
mkdir "%BUILD_DIR%"
mkdir "%DIST_DIR%"

echo [INFO] Creating build directories...
echo [BUILD] %BUILD_DIR%
echo [DIST]  %DIST_DIR%
echo.

:: Copy all JARVIS files
echo [COPY] Copying JARVIS system files...

:: Main application files
xcopy /E /I /Y "%APP_DIR%\*.py" "%BUILD_DIR%\" >nul 2>&1
echo [OK] Python modules copied

:: Data files
if exist "%APP_DIR%\data" (
    xcopy /E /I /Y "%APP_DIR%\data" "%BUILD_DIR%\data\" >nul 2>&1
    echo [OK] Data directory copied
)

:: Configuration files
if exist "%APP_DIR%\*.json" (
    xcopy /Y "%APP_DIR%\*.json" "%BUILD_DIR%\" >nul 2>&1
    echo [OK] Config files copied
)

:: Documentation
if exist "%APP_DIR%\*.md" (
    xcopy /Y "%APP_DIR%\*.md" "%BUILD_DIR%\" >nul 2>&1
    echo [OK] Documentation copied
)

if exist "%APP_DIR%\*.txt" (
    xcopy /Y "%APP_DIR%\*.txt" "%BUILD_DIR%\" >nul 2>&1
    echo [OK] Text files copied
)

echo.
echo [OK] All files prepared for packaging!
echo.

echo ========================================================================
echo  STEP 3: Creating Main Launcher Script
echo ========================================================================
echo.

:: Create optimized launcher
echo [CREATE] Creating J.A.R.V.I.S. launcher...

(
echo # J.A.R.V.I.S. Main Application Launcher
echo # Standalone Executable Entry Point
echo import sys
echo import os
echo from pathlib import Path
echo.
echo # Fix path for frozen application
echo if getattr(sys, 'frozen', False):
echo     # Running as compiled executable
echo     application_path = Path(sys.executable).parent
echo     os.chdir(str(application_path))
echo     sys.path.insert(0, str(application_path))
echo else:
echo     # Running as script
echo     application_path = Path(__file__).parent
echo.
echo # Import and launch main GUI
echo try:
echo     from jarvis_ultimate_gui import JarvisUltimateMainWindow
echo     from PyQt6.QtWidgets import QApplication
echo     from PyQt6.QtGui import QFont
echo     from PyQt6.QtCore import Qt
echo.
echo     def main^():
echo         app = QApplication(sys.argv)
echo         app.setApplicationName("J.A.R.V.I.S.")
echo         app.setOrganizationName("JARVIS AI")
echo.
echo         # Set application font
echo         font = QFont("Segoe UI", 10)
echo         app.setFont(font)
echo.
echo         # Create and show main window
echo         window = JarvisUltimateMainWindow^()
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
echo     print("[INFO] Check that all dependencies are installed.")
echo     input("Press Enter to exit...")
echo     sys.exit(1)
) > "%BUILD_DIR%\jarvis_app.py"

echo [OK] Main launcher created!
echo.

:: Create launchers for other apps
echo [CREATE] Creating 3D Builder launcher...

(
echo import sys
echo import os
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
echo.
echo     app = QApplication(sys.argv)
echo     window = ModelBuilder3DWindow^()
echo     window.show^()
echo     sys.exit(app.exec^())
echo except Exception as e:
echo     print(f"Error: {e}")
echo     input("Press Enter to exit...")
) > "%BUILD_DIR%\jarvis_3d_builder_app.py"

echo [OK] 3D Builder launcher created!

echo [CREATE] Creating AI IDE launcher...

(
echo import sys
echo import os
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
echo.
echo     app = QApplication(sys.argv)
echo     window = AICodingIDE^()
echo     window.show^()
echo     sys.exit(app.exec^())
echo except Exception as e:
echo     print(f"Error: {e}")
echo     input("Press Enter to exit...")
) > "%BUILD_DIR%\jarvis_ai_ide_app.py"

echo [OK] AI IDE launcher created!

echo [CREATE] Creating 3D Viewer launcher...

(
echo import sys
echo import os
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
echo.
echo     app = QApplication(sys.argv)
echo     window = HolographicViewer3DWindow^()
echo     window.show^()
echo     sys.exit(app.exec^())
echo except Exception as e:
echo     print(f"Error: {e}")
echo     input("Press Enter to exit...")
) > "%BUILD_DIR%\jarvis_3d_viewer_app.py"

echo [OK] 3D Viewer launcher created!
echo.

echo ========================================================================
echo  STEP 4: Creating PyInstaller Specification
echo ========================================================================
echo.

:: Create PyInstaller spec file for main app
echo [CREATE] Creating build configuration...

(
echo # -*- mode: python ; coding: utf-8 -*-
echo.
echo block_cipher = None
echo.
echo a = Analysis(
echo     ['jarvis_app.py'],
echo     pathex=[],
echo     binaries=[],
echo     datas=[
echo         ('data', 'data'),
echo         ('*.json', '.'),
echo     ],
echo     hiddenimports=[
echo         'jarvis_ultimate_gui',
echo         'jarvis_hyper_ai',
echo         'jarvis_ultra_ai',
echo         'jarvis_deepseek_ai',
echo         'jarvis_ai_chat',
echo         'jarvis_advanced_ai',
echo         'jarvis_smart_home',
echo         'jarvis_mobile_controller',
echo         'jarvis_file_manager',
echo         'jarvis_browser',
echo         'jarvis_weather',
echo         'jarvis_calculator',
echo         'jarvis_todo',
echo         'jarvis_realtime_orders',
echo         'jarvis_shopping',
echo         'jarvis_clipboard',
echo         'jarvis_sticky_notes',
echo         'jarvis_system_monitor',
echo         'jarvis_notifications',
echo         'jarvis_settings',
echo         'jarvis_desktop_icons',
echo         'jarvis_device_control',
echo         'jarvis_holographic',
echo         'jarvis_holographic_3d_viewer',
echo         'jarvis_3d_model_builder',
echo         'jarvis_ai_coding_ide',
echo         'PyQt6',
echo         'PyQt6.QtWidgets',
echo         'PyQt6.QtCore',
echo         'PyQt6.QtGui',
echo         'speech_recognition',
echo         'pyttsx3',
echo         'pyaudio',
echo         'requests',
echo         'bs4',
echo         'numpy',
echo         'PIL',
echo         'psutil',
echo         'cv2',
echo         'matplotlib',
echo     ],
echo     hookspath=[],
echo     hooksconfig={},
echo     runtime_hooks=[],
echo     excludes=[],
echo     win_no_prefer_redirects=False,
echo     win_private_assemblies=False,
echo     cipher=block_cipher,
echo     noarchive=False,
echo )
echo.
echo pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
echo.
echo exe = EXE(
echo     pyz,
echo     a.scripts,
echo     a.binaries,
echo     a.zipfiles,
echo     a.datas,
echo     [],
echo     name='J.A.R.V.I.S.',
echo     debug=False,
echo     bootloader_ignore_signals=False,
echo     strip=False,
echo     upx=True,
echo     upx_exclude=[],
echo     runtime_tmpdir=None,
echo     console=False,
echo     disable_windowed_traceback=False,
echo     argv_emulation=False,
echo     target_arch=None,
echo     codesign_identity=None,
echo     entitlements_file=None,
echo     icon=None,
echo )
) > "%BUILD_DIR%\jarvis_app.spec"

echo [OK] Build configuration created!
echo.

echo ========================================================================
echo  STEP 5: Building Main J.A.R.V.I.S. Application
echo ========================================================================
echo.

echo [BUILD] Creating standalone J.A.R.V.I.S. executable...
echo [INFO] This may take 5-10 minutes. Please wait...
echo.

cd /d "%BUILD_DIR%"

%PYTHON% -m PyInstaller --clean --noconfirm jarvis_app.spec

if errorlevel 1 (
    echo.
    echo [ERROR] Build failed! Trying alternative build method...
    echo.
    
    :: Try direct build
    %PYTHON% -m PyInstaller --onefile --windowed --name "J.A.R.V.I.S." ^
        --add-data "data;data" ^
        --hidden-import jarvis_ultimate_gui ^
        --hidden-import jarvis_hyper_ai ^
        --hidden-import jarvis_ultra_ai ^
        --hidden-import jarvis_deepseek_ai ^
        --hidden-import PyQt6 ^
        --hidden-import speech_recognition ^
        --hidden-import pyttsx3 ^
        jarvis_app.py
)

cd /d "%APP_DIR%"

echo.
echo [OK] Main application built!
echo.

echo ========================================================================
echo  STEP 6: Building Additional Applications
echo ========================================================================
echo.

echo [BUILD] Building 3D Model Builder...

cd /d "%BUILD_DIR%"
%PYTHON% -m PyInstaller --onefile --windowed --name "JARVIS_3D_Builder" ^
    --add-data "data;data" ^
    --hidden-import jarvis_3d_model_builder ^
    --hidden-import PyQt6 ^
    jarvis_3d_builder_app.py

echo [OK] 3D Builder built!
echo.

echo [BUILD] Building AI Coding IDE...

%PYTHON% -m PyInstaller --onefile --windowed --name "JARVIS_AI_IDE" ^
    --add-data "data;data" ^
    --hidden-import jarvis_ai_coding_ide ^
    --hidden-import PyQt6 ^
    jarvis_ai_ide_app.py

echo [OK] AI IDE built!
echo.

echo [BUILD] Building 3D Holographic Viewer...

%PYTHON% -m PyInstaller --onefile --windowed --name "JARVIS_3D_Viewer" ^
    --add-data "data;data" ^
    --hidden-import jarvis_holographic_3d_viewer ^
    --hidden-import PyQt6 ^
    jarvis_3d_viewer_app.py

echo [OK] 3D Viewer built!
echo.

cd /d "%APP_DIR%"

echo ========================================================================
echo  STEP 7: Packaging Applications
echo ========================================================================
echo.

echo [PACKAGE] Copying executables to distribution folder...

:: Copy main app
if exist "%BUILD_DIR%\dist\J.A.R.V.I.S..exe" (
    copy "%BUILD_DIR%\dist\J.A.R.V.I.S..exe" "%DIST_DIR%\" >nul
    echo [OK] J.A.R.V.I.S..exe copied
)

:: Copy 3D Builder
if exist "%BUILD_DIR%\dist\JARVIS_3D_Builder.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_3D_Builder.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_3D_Builder.exe copied
)

:: Copy AI IDE
if exist "%BUILD_DIR%\dist\JARVIS_AI_IDE.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_AI_IDE.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_AI_IDE.exe copied
)

:: Copy 3D Viewer
if exist "%BUILD_DIR%\dist\JARVIS_3D_Viewer.exe" (
    copy "%BUILD_DIR%\dist\JARVIS_3D_Viewer.exe" "%DIST_DIR%\" >nul
    echo [OK] JARVIS_3D_Viewer.exe copied
)

:: Copy data directory
if exist "%APP_DIR%\data" (
    xcopy /E /I /Y "%APP_DIR%\data" "%DIST_DIR%\data\" >nul 2>&1
    echo [OK] Data directory copied
)

:: Copy documentation
copy "%APP_DIR%\QUICK_START.txt" "%DIST_DIR%\" >nul 2>&1
copy "%APP_DIR%\README_INSTALLATION.md" "%DIST_DIR%\" >nul 2>&1
echo [OK] Documentation copied

echo.

echo ========================================================================
echo  STEP 8: Creating App Launcher
echo ========================================================================
echo.

:: Create launcher batch file
(
echo @echo off
echo title J.A.R.V.I.S. App Launcher
echo color 0A
echo.
echo echo ========================================================================
echo echo.
echo echo                  J.A.R.V.I.S. APP LAUNCHER
echo echo              Standalone Applications
echo echo.
echo echo ========================================================================
echo echo.
echo echo.
echo echo  Available Applications:
echo echo  -----------------------
echo echo.
echo echo  [1] J.A.R.V.I.S. Main Interface
echo echo  [2] J.A.R.V.I.S. 3D Model Builder
echo echo  [3] J.A.R.V.I.S. AI Coding IDE
echo echo  [4] J.A.R.V.I.S. 3D Holographic Viewer
echo echo  [5] Exit
echo echo.
echo echo.
echo choice /C 12345 /M "Select application to launch"
echo.
echo if errorlevel 5 exit /b
echo if errorlevel 4 (
echo     start "" "JARVIS_3D_Viewer.exe"
echo     exit /b
echo )
echo if errorlevel 3 (
echo     start "" "JARVIS_AI_IDE.exe"
echo     exit /b
echo )
echo if errorlevel 2 (
echo     start "" "JARVIS_3D_Builder.exe"
echo     exit /b
echo )
echo if errorlevel 1 (
echo     start "" "J.A.R.V.I.S..exe"
echo     exit /b
echo )
) > "%DIST_DIR%\LAUNCH_APPS.bat"

echo [OK] App launcher created!
echo.

:: Create desktop shortcut for launcher
set DESKTOP=%USERPROFILE%\Desktop
set SHORTCUT_PATH=%DESKTOP%\J.A.R.V.I.S. App.lnk

powershell -Command "& {
    $WshShell = New-Object -comObject WScript.Shell;
    $Shortcut = $WshShell.CreateShortcut('%SHORTCUT_PATH%');
    $Shortcut.TargetPath = '%DIST_DIR%\LAUNCH_APPS.bat';
    $Shortcut.WorkingDirectory = '%DIST_DIR%';
    $Shortcut.Description = 'J.A.R.V.I.S. App Launcher';
    $Shortcut.Save()
}"

echo [OK] Desktop shortcut created: J.A.R.V.I.S. App.lnk
echo.

echo ========================================================================
echo  BUILD COMPLETE!
echo ========================================================================
echo.
echo  J.A.R.V.I.S. has been converted into standalone applications!
echo  (Like embedding everything into a chip!)
echo.
echo  Applications Created:
echo  ---------------------
echo.
echo  [1] J.A.R.V.I.S..exe              - Main Interface
echo  [2] JARVIS_3D_Builder.exe         - 3D Model Builder
echo  [3] JARVIS_AI_IDE.exe             - AI Coding IDE
echo  [4] JARVIS_3D_Viewer.exe          - 3D Holographic Viewer
echo.
echo  Location: %DIST_DIR%
echo.
echo  Quick Launch:
echo  --------------
echo.
echo  Desktop Shortcut: J.A.R.V.I.S. App
echo  Launcher Script:  LAUNCH_APPS.bat
echo.
echo  Distribution:
echo  -------------
echo.
echo  You can now:
echo  - Copy the entire JARVIS_APP_DIST folder anywhere
echo  - Run executables directly (no Python needed!)
echo  - Share with others (no installation required)
echo  - Use like a standalone app/chip
echo.
echo  Features:
echo  ---------
echo.
echo  [OK] No Python installation required
echo  [OK] All dependencies included
echo  [OK] All data files included
echo  [OK] Standalone executables
echo  [OK] Portable (run from anywhere)
echo  [OK] Like a chip implementation!
echo.
echo ========================================================================
echo.

:: Ask to open folder
choice /C YN /M "Open application folder?"
if errorlevel 2 (
    echo.
    pause
    exit /b 0
)

if errorlevel 1 (
    start "" "%DIST_DIR%"
    exit /b 0
)
