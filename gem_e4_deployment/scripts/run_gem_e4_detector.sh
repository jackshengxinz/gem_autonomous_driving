#!/bin/bash

###############################################################################
# GEM E4 YOLO Detector - Quick Start Script
# Configured for ZED camera on /zed_node/rgb_raw/image
###############################################################################

<<<<<<< HEAD
# Navigate to parent directory (gem_e4_deployment)
cd "$(dirname "$0")/.." || exit 1

# Default configuration (relative to ECE484_YoloV8 root)
MODEL="${1:-../saved_models/multi_class_detector_best.pt}"
CAMERA="${2:-0}"
CONF="${3:-0.5}"
IOU="${4:-0.4}"
IMG_SIZE="${5:-640}"
=======
# Color codes for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color
>>>>>>> 6e6e0b7054ea6bd7730640a1920ec3fc7fd59f85

echo -e "${BLUE}============================================================${NC}"
echo -e "${BLUE}         GEM E4 YOLO Detector - Quick Start${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# Configuration
CAMERA_TOPIC="/zed_node/rgb_raw/image"
MODEL_PATH="saved_models/multi_class_detector_best.pt"
CONF_THRESHOLD="0.5"
IOU_THRESHOLD="0.4"
IMG_SIZE="640"

# Check if ROS2 workspace is sourced
if [ -z "$ROS_DISTRO" ]; then
    echo -e "${RED}Error: ROS2 environment not sourced!${NC}"
    echo -e "${YELLOW}Please run: source /opt/ros/<distro>/setup.bash${NC}"
    echo -e "${YELLOW}Then run: source ~/ros2_ws/install/setup.bash${NC}"
    exit 1
fi

echo -e "${GREEN}✓ ROS2 environment detected: $ROS_DISTRO${NC}"

# Check if camera topic exists
echo -e "\n${YELLOW}Checking camera topic...${NC}"
if ros2 topic list | grep -q "$CAMERA_TOPIC"; then
    echo -e "${GREEN}✓ Camera topic found: $CAMERA_TOPIC${NC}"
    
    # Check topic rate
    echo -e "${YELLOW}Checking camera rate (this may take a few seconds)...${NC}"
    RATE=$(timeout 5s ros2 topic hz $CAMERA_TOPIC 2>&1 | grep "average rate" | awk '{print $3}')
    if [ -n "$RATE" ]; then
        echo -e "${GREEN}✓ Camera publishing at ~${RATE} Hz${NC}"
    else
        echo -e "${YELLOW}⚠ Could not determine camera rate (camera may be running)${NC}"
    fi
else
    echo -e "${RED}✗ Camera topic not found: $CAMERA_TOPIC${NC}"
    echo -e "${YELLOW}Available image topics:${NC}"
    ros2 topic list | grep image || echo "  No image topics found"
    echo ""
    echo -e "${YELLOW}Is the ZED camera node running?${NC}"
    echo -e "Start it with: ${BLUE}ros2 launch zed_wrapper zed.launch.py${NC}"
    exit 1
fi

# Check if model exists
echo -e "\n${YELLOW}Checking YOLO model...${NC}"
if [ -f "$MODEL_PATH" ]; then
    MODEL_SIZE=$(du -h "$MODEL_PATH" | cut -f1)
    echo -e "${GREEN}✓ Model found: $MODEL_PATH (${MODEL_SIZE})${NC}"
else
    echo -e "${RED}✗ Model not found: $MODEL_PATH${NC}"
    echo -e "${YELLOW}Please ensure your trained model is at:${NC}"
    echo -e "  $(pwd)/$MODEL_PATH"
    exit 1
fi

# Parse command line arguments
DISPLAY="true"
SAVE_VIDEO="false"
LOGGING="true"

while [[ $# -gt 0 ]]; do
    case $1 in
        --no-display)
            DISPLAY="false"
            shift
            ;;
        --save-video)
            SAVE_VIDEO="true"
            shift
            ;;
        --no-logging)
            LOGGING="false"
            shift
            ;;
        --conf)
            CONF_THRESHOLD="$2"
            shift 2
            ;;
        --img-size)
            IMG_SIZE="$2"
            shift 2
            ;;
        --model)
            MODEL_PATH="$2"
            shift 2
            ;;
        --help|-h)
            echo ""
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  --no-display      Disable video display (for headless operation)"
            echo "  --save-video      Save output video to logs folder"
            echo "  --no-logging      Disable data logging"
            echo "  --conf THRESHOLD  Set confidence threshold (default: 0.5)"
            echo "  --img-size SIZE   Set input image size (default: 640)"
            echo "  --model PATH      Path to YOLO model (default: $MODEL_PATH)"
            echo "  --help, -h        Show this help message"
            echo ""
            echo "Examples:"
            echo "  $0                              # Run with default settings"
            echo "  $0 --no-display                 # Run without display (headless)"
            echo "  $0 --save-video --conf 0.6      # Save video with 60% confidence"
            echo "  $0 --img-size 416               # Use smaller image size for speed"
            echo ""
            exit 0
            ;;
        *)
            echo -e "${RED}Unknown option: $1${NC}"
            echo "Use --help for usage information"
            exit 1
            ;;
    esac
done

# Display configuration
echo ""
echo -e "${BLUE}Configuration:${NC}"
echo -e "  Camera Topic:        ${GREEN}$CAMERA_TOPIC${NC}"
echo -e "  Model:               ${GREEN}$MODEL_PATH${NC}"
echo -e "  Confidence:          ${GREEN}$CONF_THRESHOLD${NC}"
echo -e "  IOU Threshold:       ${GREEN}$IOU_THRESHOLD${NC}"
echo -e "  Image Size:          ${GREEN}$IMG_SIZE${NC}"
echo -e "  Display:             ${GREEN}$DISPLAY${NC}"
echo -e "  Save Video:          ${GREEN}$SAVE_VIDEO${NC}"
echo -e "  Logging:             ${GREEN}$LOGGING${NC}"
echo ""
echo -e "${BLUE}Published Topics:${NC}"
echo -e "  Detections:          ${GREEN}/gem_e4/detections${NC}"
echo -e "  Annotated Image:     ${GREEN}/gem_e4/annotated_image${NC}"
echo ""

# Build command
CMD="ros2 run gem_e4_detector detector"
CMD="$CMD --camera-topic $CAMERA_TOPIC"
CMD="$CMD --model $MODEL_PATH"
CMD="$CMD --conf $CONF_THRESHOLD"
CMD="$CMD --iou $IOU_THRESHOLD"
CMD="$CMD --img-size $IMG_SIZE"

if [ "$DISPLAY" = "false" ]; then
    CMD="$CMD --no-display"
fi

if [ "$SAVE_VIDEO" = "true" ]; then
    CMD="$CMD --save-video"
fi

if [ "$LOGGING" = "false" ]; then
    CMD="$CMD --no-logging"
fi

echo -e "${YELLOW}Starting detector...${NC}"
echo -e "${BLUE}============================================================${NC}"
echo ""

# Run the detector
eval $CMD

# Cleanup message
echo ""
echo -e "${BLUE}============================================================${NC}"
echo -e "${YELLOW}Detector stopped${NC}"
if [ "$LOGGING" = "true" ]; then
    echo -e "${GREEN}Logs saved to: gem_e4_logs/${NC}"
fi
echo -e "${BLUE}============================================================${NC}"
