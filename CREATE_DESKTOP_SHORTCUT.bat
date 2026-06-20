@echo off
title Create J.A.R.V.I.S. Desktop Shortcut
color 0A

:: Creates desktop shortcut for J.A.R.V.I.S.

echo.
echo ========================================================================
echo.
echo              Creating J.A.R.V.I.S. Desktop Shortcut
echo.
echo ========================================================================
echo.

:: Get current directory
set APP_DIR=%CD%
set DESKTOP=%USERPROFILE%\Desktop

echo [INFO] Application location: %APP_DIR%
echo [INFO] Desktop location: %DESKTOP%
echo.

:: Check if main GUI exists
if not exist "%APP_DIR%\jarvis_ultimate_gui.py" (
    echo [ERROR] jarvis_ultimate_gui.py not found!
    echo [INFO] Please run this script from the J.A.R.V.I.S. folder.
    pause
    exit /b 1
)

echo [OK] J.A.R.V.I.S. files found!
echo.

:: Check if Python exists
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found!
    echo [INFO] Please install Python first.
    pause
    exit /b 1
)

echo [OK] Python detected!
echo.

:: Create main shortcut
echo [CREATE] Creating J.A.R.V.I.S. desktop shortcut...

powershell -Command "& {
    $WshShell = New-Object -comObject WScript.Shell;
    $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\J.A.R.V.I.S..lnk');
    $Shortcut.TargetPath = '%APP_DIR%\JARVIS.bat';
    $Shortcut.WorkingDirectory = '%APP_DIR%';
    $Shortcut.Description = 'J.A.R.V.I.S. - Just A Rather Very Intelligent System';
    $Shortcut.WindowStyle = 1;
    $Shortcut.Save();
    Write-Host '[OK] Desktop shortcut created: J.A.R.V.I.S..lnk'
}"

if errorlevel 1 (
    echo [ERROR] Failed to create shortcut!
    pause
    exit /b 1
)

echo.
echo [OK] Desktop shortcut created successfully!
echo.

:: Create shortcuts for other apps
echo [CREATE] Creating additional shortcuts...

:: 3D Builder shortcut
if exist "%APP_DIR%\3D_BUILDER.bat" (
    powershell -Command "& {
        $WshShell = New-Object -comObject WScript.Shell;
        $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\JARVIS 3D Builder.lnk');
        $Shortcut.TargetPath = '%APP_DIR%\3D_BUILDER.bat';
        $Shortcut.WorkingDirectory = '%APP_DIR%';
        $Shortcut.Description = 'J.A.R.V.I.S. 3D Model Builder';
        $Shortcut.WindowStyle = 1;
        $Shortcut.Save();
        Write-Host '[OK] Created: JARVIS 3D Builder.lnk'
    }"
)

:: AI IDE shortcut
if exist "%APP_DIR%\AI_IDE.bat" (
    powershell -Command "& {
        $WshShell = New-Object -comObject WScript.Shell;
        $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\JARVIS AI IDE.lnk');
        $Shortcut.TargetPath = '%APP_DIR%\AI_IDE.bat';
        $Shortcut.WorkingDirectory = '%APP_DIR%';
        $Shortcut.Description = 'J.A.R.V.I.S. AI Coding IDE';
        $Shortcut.WindowStyle = 1;
        $Shortcut.Save();
        Write-Host '[OK] Created: JARVIS AI IDE.lnk'
    }"
)

:: 3D Viewer shortcut
if exist "%APP_DIR%\3D_VIEWER.bat" (
    powershell -Command "& {
        $WshShell = New-Object -comObject WScript.Shell;
        $Shortcut = $WshShell.CreateShortcut('%DESKTOP%\JARVIS 3D Viewer.lnk');
        $Shortcut.TargetPath = '%APP_DIR%\3D_VIEWER.bat';
        $Shortcut.WorkingDirectory = '%APP_DIR%';
        $Shortcut.Description = 'J.A.R.V.I.S. 3D Holographic Viewer';
        $Shortcut.WindowStyle = 1;
        $Shortcut.Save();
        Write-Host '[OK] Created: JARVIS 3D Viewer.lnk'
    }"
)

echo.
echo ========================================================================
echo  SHORTCUTS CREATED SUCCESSFULLY!
echo ========================================================================
echo.
echo  Desktop Shortcuts:
echo  ------------------
echo.
echo  [1] J.A.R.V.I.S..lnk              - Main AI Assistant
echo  [2] JARVIS 3D Builder.lnk         - 3D Model Builder
echo  [3] JARVIS AI IDE.lnk             - AI Coding IDE
echo  [4] JARVIS 3D Viewer.lnk          - 3D Holographic Viewer
echo.
echo  You can now launch J.A.R.V.I.S. from your desktop!
echo.
echo ========================================================================
echo.

choice /C YN /M "Open desktop to see shortcuts?"
if errorlevel 2 (
    echo.
    pause
    exit /b 0
)

if errorlevel 1 (
    explorer.exe "%DESKTOP%"
    exit /b 0
)
