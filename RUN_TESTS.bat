@echo off
REM SiliconFlow Test Suite Runner - Windows Batch File
REM This script helps run all SiliconFlow compatibility tests

echo ====================================================
echo SiliconFlow Compatibility Test Suite
echo ====================================================
echo.

REM Check Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Python not found in PATH
    echo Please install Python 3.13+ and add it to PATH
    pause
    exit /b 1
)

REM Check for API key
if not defined SILICONFLOW_API_KEY (
    if not defined OPENAI_API_KEY (
        echo [WARNING] No API key found!
        echo Please set SILICONFLOW_API_KEY or OPENAI_API_KEY environment variable
        echo Example: set SILICONFLOW_API_KEY=your-key-here
        echo.
        set /p run_anyway="Continue anyway? (y/n): "
        if /i not "%run_anyway%"=="y" exit /b 1
    ) else (
        echo [INFO] Using OPENAI_API_KEY (for OpenAI API compatibility)
    )
) else (
    echo [INFO] Using SILICONFLOW_API_KEY
)

:menu
echo.
echo ====================================================
echo Select Test to Run:
echo ====================================================
echo 1. Setup SiliconFlow Environment
echo 2. Run Diagnostic Tests
echo 3. Run Comprehensive Tests
echo 4. Run Minimal StrReplaceFile Test
echo 5. Run Quick Test
echo 6. Run All Tests
echo 7. Exit
echo.
set /p choice="Enter choice (1-7): "

if "%choice%"=="1" goto setup
if "%choice%"=="2" goto diagnose
if "%choice%"=="3" goto comprehensive
if "%choice%"=="4" goto minimal
if "%choice%"=="5" goto quick
if "%choice%"=="6" goto all
if "%choice%"=="7" goto end
echo Invalid choice. Please try again.
goto menu

:setup
echo.
echo ====================================================
echo Running Setup...
echo ====================================================
python setup_siliconflow_env.py
if %errorlevel% neq 0 (
    echo [ERROR] Setup failed!
    pause
)
goto menu

:diagnose
echo.
echo ====================================================
echo Running Diagnostic Tests...
echo ====================================================
python diagnose_siliconflow.py
if %errorlevel% neq 0 (
    echo [WARNING] Some tests failed - check output above
)
pause
goto menu

:comprehensive
echo.
echo ====================================================
echo Running Comprehensive Tests...
echo ====================================================
echo This will take several minutes...
python test_siliconflow_comprehensive.py
if %errorlevel% neq 0 (
    echo [WARNING] Some tests failed - check output above
)
pause
goto menu

:minimal
echo.
echo ====================================================
echo Running Minimal StrReplaceFile Test...
echo ====================================================
python minimal_strreplace_test.py
if %errorlevel% neq 0 (
    echo [WARNING] Test failed or timed out - this confirms the reported issue
)
pause
goto menu

:quick
echo.
echo ====================================================
echo Running Quick Test...
echo ====================================================
python test_siliconflow_quick.py
if %errorlevel% neq 0 (
    echo [WARNING] Test failed
)
pause
goto menu

:all
echo.
echo ====================================================
echo Running ALL TESTS - This will take several minutes!
echo ====================================================
echo Step 1: Setup...
python setup_siliconflow_env.py
if %errorlevel% neq 0 (
    echo [ERROR] Setup failed, skipping other tests
    pause
    goto menu
)

echo.
echo Step 2: Diagnostics...
python diagnose_siliconflow.py
if %errorlevel% neq 0 (
    echo [WARNING] Diagnostic tests failed
)

echo.
echo Step 3: Minimal test (may hang if issue exists)...
timeout /t 5 >nul
python minimal_strreplace_test.py
if %errorlevel% neq 0 (
    echo [WARNING] StrReplaceFile test failed or timed out
)

echo.
echo Step 4: Comprehensive tests...
echo This will take several minutes...
python test_siliconflow_comprehensive.py
if %errorlevel% neq 0 (
    echo [WARNING] Some comprehensive tests failed
)

echo.
echo ====================================================
echo All tests completed!
echo ====================================================
pause
goto menu

:end
echo.
echo Exiting...
timeout /t 2 >nul
exit /b 0
