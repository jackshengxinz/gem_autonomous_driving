# Project Summary: Multi-Class YOLO Detector

## 🎯 Objective

Fine-tune YOLO models to detect 4 classes:
1. **peace** - Peace hand gesture
2. **peace_inverted** - Inverted peace gesture
3. **stop_sign** - Traffic stop signs
4. **traffic_cone** - Traffic/construction cones

## 📦 What's Included

### Core Scripts

| Script | Purpose | Key Features |
|--------|---------|--------------|
| `tools/download_hagrid_peace.py` | Download peace gestures from HaGRID | Selective download (~5-10GB vs 82GB) |
| `tools/convert_hagrid_to_yolo.py` | Convert HaGRID to YOLO format | Handles bbox conversion, class mapping |
| `tools/download_traffic_datasets.py` | Guide for traffic datasets | Instructions for COCO, Open Images, Roboflow |
| `tools/merge_datasets.py` | Merge multiple YOLO datasets | Unified class mapping, preserves splits |
| `train_combined_detector.py` | Train multi-class detector | Transfer learning, validation, export |
| `train_yolo_peace.py` | Train peace gestures only | Single-class training option |
| `verify_datasets.py` | Verify dataset structure | Check images, labels, class distribution |

### Automation

| File | Purpose |
|------|---------|
| `run_complete_workflow.sh` | End-to-end automated pipeline |
| `requirements_peace_training.txt` | Python dependencies |

### Documentation

| File | Content |
|------|---------|
| `README_COMBINED_DETECTOR.md` | Complete guide for multi-class detection |
| `README_PEACE_TRAINING.md` | Guide for peace gestures only |
| `QUICKSTART.md` | 5-minute quick start guide |
| `PROJECT_SUMMARY.md` | This file |

## 🔄 Complete Workflow

```
1. Download HaGRID Peace Gestures
   ↓
2. Convert to YOLO Format
   ↓
3. Download Traffic Datasets (Stop Signs + Cones)
   ↓
4. Merge All Datasets
   ↓
5. Train Multi-Class Detector
   ↓
6. Validate & Export
   ↓
7. Deploy
```

## 📊 Dataset Breakdown

### HaGRID Peace Gestures
- **Source**: [HaGRID Dataset](https://github.com/hukenovs/hagrid)
- **Classes**: peace, peace_inverted
- **Size**: ~5-10GB (subsample) or ~40GB (full)
- **Quality**: High-quality hand gesture annotations
- **Format**: COCO → Converted to YOLO

### Stop Signs
- **Recommended Sources**:
  - COCO Dataset (class 13)
  - Roboflow Universe
  - Open Images (/m/015qff)
- **Size**: ~2-3GB
- **Format**: YOLO

### Traffic Cones
- **Recommended Sources**:
  - Open Images (/m/01x3z)
  - Roboflow Universe
  - Construction safety datasets
- **Size**: ~1-2GB
- **Format**: YOLO

## 🚀 Key Features

### 1. Selective Data Download
- Download only required classes from HaGRID
- Reduces dataset size from 82GB to ~5-10GB
- Saves time and storage

### 2. Flexible Dataset Merging
- Combine multiple YOLO datasets
- Automatic class ID remapping
- Preserves train/val/test splits
- Handles class imbalance

### 3. Transfer Learning
- Start from YOLO11 pretrained weights
- Fine-tune on custom classes
- Faster convergence
- Better performance with less data

### 4. Production-Ready
- Export to multiple formats (ONNX, TensorRT, TFLite)
- Optimized inference
- Easy deployment

## 💻 Usage Examples

### Quick Training (Peace Gestures Only)

```bash
# Download and train on peace gestures only
python tools/download_hagrid_peace.py --dataset_type subsample
python tools/convert_hagrid_to_yolo.py
python train_yolo_peace.py --epochs 100
```

### Full Multi-Class Training

```bash
# Complete workflow with all classes
./run_complete_workflow.sh
```

### Custom Configuration

```bash
# Train with custom settings
python train_combined_detector.py \
    --dataset combined_dataset/dataset.yaml \
    --model yolo11m.pt \
    --epochs 200 \
    --batch 32 \
    --imgsz 1280 \
    --device 0,1
```

### Inference

```python
from ultralytics import YOLO

# Load model
model = YOLO('path/to/best.pt')

# Predict
results = model('image.jpg')

# Process results
for r in results:
    print(r.boxes.cls)  # Classes
    print(r.boxes.conf)  # Confidences
    print(r.boxes.xyxy)  # Bounding boxes
```

## 📈 Performance Expectations

### Training Time (RTX 3090)

| Model | Dataset Size | Epochs | Time |
|-------|-------------|--------|------|
| yolo11n | Subsample | 100 | ~3 hours |
| yolo11s | Subsample | 150 | ~5-7 hours |
| yolo11m | Full | 200 | ~15-20 hours |

### Inference Speed

| Model | GPU (RTX 3090) | CPU (i9) | Edge (Jetson Nano) |
|-------|----------------|----------|-------------------|
| yolo11n | ~5ms | ~50ms | ~200ms |
| yolo11s | ~8ms | ~80ms | ~350ms |
| yolo11m | ~15ms | ~150ms | ~600ms |

### Expected Accuracy

| Class | mAP50 | Notes |
|-------|-------|-------|
| peace | 0.90-0.95 | High quality HaGRID data |
| peace_inverted | 0.90-0.95 | High quality HaGRID data |
| stop_sign | 0.85-0.92 | Depends on dataset quality |
| traffic_cone | 0.80-0.88 | Varies by lighting/conditions |
| **Overall** | **0.85-0.92** | Combined mAP50 |

## 🛠️ Technical Details

### Architecture
- **Base**: YOLO11 (Ultralytics)
- **Backbone**: CSPDarknet
- **Neck**: PANet
- **Head**: Detection head with 4 classes

### Training Strategy
- **Transfer Learning**: Start from COCO pretrained weights
- **Optimizer**: AdamW
- **Learning Rate**: 0.01 → 0.0001 (cosine decay)
- **Augmentation**: Mosaic, HSV, flip, scale, translate
- **Early Stopping**: 50 epochs patience

### Dataset Format
- **Input**: YOLO format (class_id x_center y_center width height)
- **Normalization**: All coordinates normalized to [0, 1]
- **Image Size**: 640x640 (default), configurable

## 📋 Requirements

### Hardware
- **Minimum**: 8GB GPU, 16GB RAM, 50GB storage
- **Recommended**: 16GB+ GPU, 32GB RAM, 100GB storage
- **CPU Training**: Possible but 10-20x slower

### Software
- Python 3.8+
- PyTorch 2.0+
- CUDA 11.8+ (for GPU)
- See `requirements_peace_training.txt` for full list

## 🎓 Best Practices

### 1. Data Quality
- Use high-quality, diverse training data
- Balance classes (or use weighted loss)
- Include edge cases in validation set

### 2. Training
- Start with small model and subsample data
- Monitor validation metrics (not just training loss)
- Use early stopping to prevent overfitting
- Experiment with augmentation parameters

### 3. Validation
- Test on diverse, unseen data
- Check per-class performance
- Analyze failure cases
- Use confusion matrix

### 4. Deployment
- Export to appropriate format for target platform
- Optimize for inference speed vs accuracy
- Monitor performance in production
- Collect edge cases for retraining

## 🔧 Customization

### Add More Classes

1. Download additional datasets in YOLO format
2. Update class mapping in `tools/merge_datasets.py`:
   ```python
   class_mapping = {
       'peace': 0,
       'peace_inverted': 1,
       'stop_sign': 2,
       'traffic_cone': 3,
       'your_new_class': 4  # Add here
   }
   ```
3. Merge datasets and retrain

### Adjust Hyperparameters

Edit training config in `train_combined_detector.py` or pass as arguments:
```bash
python train_combined_detector.py \
    --lr0 0.02 \
    --weight_decay 0.001 \
    --mosaic 0.8 \
    --mixup 0.1
```

### Use Different YOLO Version

```python
# In training script
model = YOLO('yolov8n.pt')  # Use YOLOv8
model = YOLO('yolov10n.pt')  # Use YOLOv10
```

## 📚 Resources

### Documentation
- [Ultralytics YOLO Docs](https://docs.ultralytics.com)
- [HaGRID Dataset](https://github.com/hukenovs/hagrid)
- [COCO Dataset](https://cocodataset.org/)
- [Roboflow Universe](https://universe.roboflow.com/)

### Papers
- [HaGRIDv2 Paper](https://arxiv.org/abs/2412.01508)
- [YOLO Series Papers](https://docs.ultralytics.com/models/)

### Community
- [Ultralytics Discord](https://discord.com/invite/ultralytics)
- [Ultralytics GitHub](https://github.com/ultralytics/ultralytics)

## 🐛 Troubleshooting

See `README_COMBINED_DETECTOR.md` for detailed troubleshooting guide.

Common issues:
- **OOM**: Reduce batch size or image size
- **Slow training**: Enable caching, use GPU, reduce workers
- **Poor accuracy**: Check data quality, balance classes, increase epochs
- **Dataset errors**: Run `verify_datasets.py` to check structure

## 📄 License

- **Training Code**: MIT License
- **HaGRID Dataset**: CC BY-SA 4.0
- **Ultralytics YOLO**: AGPL-3.0 or Enterprise
- **COCO Dataset**: CC BY 4.0

## 🙏 Acknowledgments

- **Ultralytics** for YOLO framework
- **HaGRID Team** for gesture dataset
- **COCO Team** for object detection dataset
- **Open Images Team** for large-scale dataset

## 📧 Contact

For questions or issues:
1. Check documentation files
2. Review troubleshooting section
3. Search existing issues on GitHub
4. Open new issue with details

---

**Ready to start?** See `QUICKSTART.md` for 5-minute setup guide!


