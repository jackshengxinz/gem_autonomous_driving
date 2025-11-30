#!/bin/bash
# Shell script to run YOLO detector on GEM E4 vehicle (Linux/Unix)

echo "===================================="
echo "GEM E4 YOLO Detector Launcher"
echo "===================================="
echo

# Navigate to parent directory (gem_e4_deployment)
cd "$(dirname "$0")/.." || exit 1

# Default configuration (relative to ECE484_YoloV8 root)
MODEL="${1:-../saved_models/multi_class_detector_best.pt}"
CAMERA="${2:-0}"
CONF="${3:-0.5}"
IOU="${4:-0.4}"
IMG_SIZE="${5:-640}"

echo "Starting detector with:"
echo "  Model: $MODEL"
echo "  Camera: $CAMERA"
echo "  Confidence: $CONF"
echo "  IoU: $IOU"
echo "  Image Size: $IMG_SIZE"
echo
echo "Press Ctrl+C to stop"
echo

# Run the detector
python gem_e4_yolo_detector.py \
    --model "$MODEL" \
    --camera "$CAMERA" \
    --conf "$CONF" \
    --iou "$IOU" \
    --img-size "$IMG_SIZE" \
    --save-video

