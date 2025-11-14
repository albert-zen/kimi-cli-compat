@echo off
REM Test version - shows what would happen without making changes

echo =========================================
echo Kimi CLI Installation Test (DRY RUN)
echo =========================================
echo.

REM Get the directory where this script is located
set "SCRIPT_DIR=%~dp0"
set "KIMI_EXE_PATH=%SCRIPT_DIR%dist\kimi.exe"
set "KIMI_BIN_DIR=%USERPROFILE%\.local\bin"

echo [INFO] Script directory: %SCRIPT_DIR%
echo [INFO] Kimi.exe path: %KIMI_EXE_PATH%
echo [INFO] Target bin directory: %KIMI_BIN_DIR%
echo.

REM Check if kimi.exe exists
if not exist "%KIMI_EXE_PATH%" (
    echo [ERROR] kimi.exe not found at %KIMI_EXE_PATH%
    echo [ERROR] Please build it first with: uv run pyinstaller kimi.spec
    echo.
    pause
    exit /b 1
)

echo [OK] Found kimi.exe
echo.

REM Check if bin directory exists
if not exist "%KIMI_BIN_DIR%" (
    echo [INFO] Directory %KIMI_BIN_DIR% does not exist (will be created)
) else (
    echo [INFO] Directory %KIMI_BIN_DIR% already exists
)
echo.

REM Check PATH
echo [INFO] Checking if %KIMI_BIN_DIR% is already in PATH...
echo %PATH% | findstr /C:"%KIMI_BIN_DIR%" >nul

if %errorlevel% equ 0 (
    echo [INFO] %KIMI_BIN_DIR% is already in PATH.
) else (
    echo [INFO] %KIMI_BIN_DIR% is NOT in PATH (will be added)
)
echo.

echo =========================================
echo DRY RUN COMPLETE
echo =========================================
echo.
echo Ready to install. Run install.bat to proceed.
echo.
pause