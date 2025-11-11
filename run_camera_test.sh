#!/bin/bash
# Quick shell script to run camera test
# Make executable with: chmod +x run_camera_test.sh

# Fix for OpenMP duplicate library warning
export KMP_DUPLICATE_LIB_OK=TRUE

echo "========================================"
echo "YOLO Camera Performance Test"
echo "========================================"
echo ""

# Check if Python is available
if ! command -v python &> /dev/null; then
    if ! command -v python3 &> /dev/null; then
        echo "Error: Python is not installed or not in PATH"
        echo "Please install Python 3.8+ and try again"
        exit 1
    else
        PYTHON_CMD="python3"
    fi
else
    PYTHON_CMD="python"
fi

echo "Using: $($PYTHON_CMD --version)"
echo "Starting camera test..."
echo "Press 'q' in the video window to quit"
echo ""

# Run the quick camera test
$PYTHON_CMD quick_camera_test.py

echo ""
echo "Test completed!"

