@echo off
REM Batch script to run YOLO detector on GEM E4 vehicle (Windows)

echo ====================================
echo GEM E4 YOLO Detector Launcher
echo ====================================
echo.

REM Navigate to parent directory (gem_e4_deployment)
cd /d "%~dp0.."

REM Default configuration (relative to ECE484_YoloV8 root)
set MODEL=..\saved_models\multi_class_detector_best.pt
set CAMERA=0
set CONF=0.5
set IOU=0.4
set IMG_SIZE=640

REM Parse command line arguments (optional)
if not "%1"=="" set MODEL=%1
if not "%2"=="" set CAMERA=%2
if not "%3"=="" set CONF=%3

echo Starting detector with:
echo   Model: %MODEL%
echo   Camera: %CAMERA%
echo   Confidence: %CONF%
echo   IoU: %IOU%
echo   Image Size: %IMG_SIZE%
echo.
echo Press Ctrl+C to stop
echo.

REM Run the detector
python gem_e4_yolo_detector.py ^
    --model %MODEL% ^
    --camera %CAMERA% ^
    --conf %CONF% ^
    --iou %IOU% ^
    --img-size %IMG_SIZE% ^
    --save-video

pause

