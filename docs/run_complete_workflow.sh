#!/bin/bash
# Complete workflow for training multi-class detector
# Peace gestures + Stop signs + Traffic cones

set -e  # Exit on error

echo "======================================================================"
echo "Multi-Class Object Detector Training Workflow"
echo "Classes: peace, peace_inverted, stop_sign, traffic_cone"
echo "======================================================================"

# Configuration
HAGRID_DIR="hagrid_peace"
YOLO_PEACE_DIR="yolo_peace_dataset"
TRAFFIC_DIR="traffic_data"
COMBINED_DIR="combined_dataset"
PROJECT_NAME="combined_detector_training"
EXPERIMENT_NAME="multi_class_detector"
MODEL="yolo11s.pt"
EPOCHS=150
BATCH=16
DEVICE="0"

# Step 1: Download HaGRID peace gestures
echo ""
echo "======================================================================"
echo "Step 1: Download HaGRID Peace Gestures"
echo "======================================================================"
if [ ! -d "$HAGRID_DIR" ]; then
    python tools/download_hagrid_peace.py \
        --output_dir "$HAGRID_DIR" \
        --gestures peace peace_inverted \
        --dataset_type subsample
else
    echo "HaGRID data already exists at $HAGRID_DIR"
fi

# Step 2: Convert HaGRID to YOLO format
echo ""
echo "======================================================================"
echo "Step 2: Convert HaGRID to YOLO Format"
echo "======================================================================"
if [ ! -d "$YOLO_PEACE_DIR" ]; then
    python tools/convert_hagrid_to_yolo.py \
        --hagrid_dir "$HAGRID_DIR" \
        --output_dir "$YOLO_PEACE_DIR" \
        --gestures peace peace_inverted
else
    echo "YOLO peace dataset already exists at $YOLO_PEACE_DIR"
fi

# Step 3: Download traffic datasets
echo ""
echo "======================================================================"
echo "Step 3: Prepare Traffic Sign and Cone Datasets"
echo "======================================================================"
python tools/download_traffic_datasets.py \
    --output_dir "$TRAFFIC_DIR" \
    --create_instructions

echo ""
echo "IMPORTANT: Please download stop sign and traffic cone datasets"
echo "Follow instructions in: $TRAFFIC_DIR/DOWNLOAD_INSTRUCTIONS.md"
echo ""
echo "Quick options:"
echo "  1. Use Roboflow Universe (easiest)"
echo "  2. Use COCO dataset for stop signs"
echo "  3. Use Open Images for traffic cones"
echo ""
read -p "Have you downloaded the traffic datasets? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Please download datasets first, then run this script again"
    exit 1
fi

# Get paths to traffic datasets
read -p "Enter path to stop signs dataset (YOLO format): " STOP_SIGNS_DIR
read -p "Enter path to traffic cones dataset (YOLO format): " TRAFFIC_CONES_DIR

# Step 4: Merge datasets
echo ""
echo "======================================================================"
echo "Step 4: Merge All Datasets"
echo "======================================================================"
python tools/merge_datasets.py \
    --hagrid "$YOLO_PEACE_DIR" \
    --stop_signs "$STOP_SIGNS_DIR" \
    --traffic_cones "$TRAFFIC_CONES_DIR" \
    --output "$COMBINED_DIR"

# Step 5: Train combined detector
echo ""
echo "======================================================================"
echo "Step 5: Train Multi-Class Detector"
echo "======================================================================"
python train_combined_detector.py \
    --dataset "$COMBINED_DIR/dataset.yaml" \
    --model "$MODEL" \
    --epochs "$EPOCHS" \
    --batch "$BATCH" \
    --device "$DEVICE" \
    --project "$PROJECT_NAME" \
    --name "$EXPERIMENT_NAME"

# Step 6: Validate model
echo ""
echo "======================================================================"
echo "Step 6: Validate Trained Model"
echo "======================================================================"
python train_combined_detector.py \
    --mode validate \
    --weights "$PROJECT_NAME/$EXPERIMENT_NAME/weights/best.pt" \
    --dataset "$COMBINED_DIR/dataset.yaml" \
    --device "$DEVICE"

echo ""
echo "======================================================================"
echo "WORKFLOW COMPLETE!"
echo "======================================================================"
echo "Trained model: $PROJECT_NAME/$EXPERIMENT_NAME/weights/best.pt"
echo ""
echo "Next steps:"
echo "  1. Test on images: python train_combined_detector.py --mode test --weights $PROJECT_NAME/$EXPERIMENT_NAME/weights/best.pt --test_images image.jpg"
echo "  2. Export model: python tools/train_yolo_peace.py --mode export --weights $PROJECT_NAME/$EXPERIMENT_NAME/weights/best.pt"
echo "  3. Deploy for inference"
echo ""

