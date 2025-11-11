@echo off
REM Quick batch file to run camera test on Windows
REM Double-click this file to run the camera test

REM Fix for OpenMP duplicate library warning
set KMP_DUPLICATE_LIB_OK=TRUE

echo ========================================
echo YOLO Camera Performance Test
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ and try again
    pause
    exit /b 1
)

echo Starting camera test...
echo Press 'q' in the video window to quit
echo.

REM Run the quick camera test
python quick_camera_test.py

echo.
echo Test completed!
pause

