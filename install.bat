@echo off
REM Kimi CLI Global Installer for Windows
REM This script adds Kimi CLI to your system PATH

echo =========================================
echo Kimi CLI Global Installation
echo =========================================
echo.

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
set "KIMI_EXE_PATH=%SCRIPT_DIR%dist\kimi.exe"
set "KIMI_BIN_DIR=%USERPROFILE%\.local\bin"

REM Check if kimi.exe exists
if not exist "%KIMI_EXE_PATH%" (
    echo Error: kimi.exe not found at %KIMI_EXE_PATH%
    echo Please build it first with: uv run pyinstaller kimi.spec
    echo.
    pause
    exit /b 1
)

echo Found kimi.exe at: %KIMI_EXE_PATH%
echo.

REM Create bin directory if it doesn't exist
if not exist "%KIMI_BIN_DIR%" (
    echo Creating directory: %KIMI_BIN_DIR%
    mkdir "%KIMI_BIN_DIR%"
)

REM Copy kimi.exe to the bin directory
echo Copying kimi.exe to %KIMI_BIN_DIR%
copy /Y "%KIMI_EXE_PATH%" "%KIMI_BIN_DIR%\kimi.exe" >nul

if %errorlevel% neq 0 (
    echo Error: Failed to copy kimi.exe
    echo Please run this script as Administrator
    echo.
    pause
    exit /b 1
)

echo Successfully copied kimi.exe to %KIMI_BIN_DIR%\kimi.exe
echo.

REM Check if the directory is already in PATH
echo Checking PATH variable...
echo %PATH% | findstr /C:"%KIMI_BIN_DIR%" >nul

if %errorlevel% equ 0 (
    echo %KIMI_BIN_DIR% is already in your PATH.
) else (
    echo Adding %KIMI_BIN_DIR% to your PATH...
    
    REM Add to user PATH permanently
    setx PATH "%PATH%;%KIMI_BIN_DIR%" >nul
    
    if %errorlevel% equ 0 (
        echo Successfully added %KIMI_BIN_DIR% to your PATH.
        echo.
        echo NOTE: You need to restart your Command Prompt or PowerShell
        echo       for the PATH changes to take effect.
    ) else (
        echo Warning: Could not automatically add to PATH.
        echo Please manually add this directory to your PATH:
        echo   %KIMI_BIN_DIR%
        echo.
    )
)

echo.
echo =========================================
echo Installation complete!
echo =========================================
echo.
echo You can now use 'kimi' command anywhere:
echo   kimi --help
echo   kimi config setup
echo   kimi
echo.
echo If 'kimi' is not recognized, please restart your terminal.
echo.
pause