# Multi-Class Object Detector: Peace Gestures + Traffic Objects

> Fine-tune YOLO models to detect **peace gestures**, **stop signs**, and **traffic cones** with reduced dataset size (5-10GB vs 82GB)

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![PyTorch](https://img.shields.io/badge/PyTorch-2.0+-red.svg)](https://pytorch.org/)
[![Ultralytics](https://img.shields.io/badge/Ultralytics-YOLO11-green.svg)](https://github.com/ultralytics/ultralytics)

## 🎯 What This Does

Train a single YOLO model to detect **4 classes**:
- ✌️ **peace** - Peace hand gesture
- 🖖 **peace_inverted** - Inverted peace gesture
- 🛑 **stop_sign** - Traffic stop signs
- 🚧 **traffic_cone** - Traffic/construction cones

## ⚡ Quick Start

```bash
# 1. Install dependencies
pip install -r requirements_peace_training.txt

# 2. Download peace gestures (5-10GB instead of 82GB!)
python tools/download_hagrid_peace.py --dataset_type subsample

# 3. Convert to YOLO format
python tools/convert_hagrid_to_yolo.py

# 4. Download traffic datasets (follow instructions)
python tools/download_traffic_datasets.py

# 5. Merge all datasets
python merge_datasets.py \
    --hagrid yolo_peace_dataset \
    --stop_signs path/to/stop_signs \
    --traffic_cones path/to/cones

# 6. Train!
python train_combined_detector.py --epochs 150

# 7. Run inference
python scripts/run_inference.py --model path/to/best.pt --source test.jpg
```

**See [QUICKSTART.md](QUICKSTART.md) for detailed 5-minute setup guide.**

## 📚 Documentation

| Document | Description |
|----------|-------------|
| **[QUICKSTART.md](QUICKSTART.md)** | 5-minute quick start guide |
| **[README_COMBINED_DETECTOR.md](README_COMBINED_DETECTOR.md)** | Complete guide for multi-class detection |
| **[README_PEACE_TRAINING.md](README_PEACE_TRAINING.md)** | Guide for peace gestures only |
| **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** | Technical overview and architecture |

## 🛠️ Scripts

### Core Pipeline

| Script | Purpose |
|--------|---------|
| `tools/download_hagrid_peace.py` | Download peace gestures from HaGRID (selective, reduced size) |
| `tools/convert_hagrid_to_yolo.py` | Convert HaGRID annotations to YOLO format |
| `tools/download_traffic_datasets.py` | Instructions for downloading traffic datasets |
| `tools/merge_datasets.py` | Merge multiple YOLO datasets into one |
| `train_combined_detector.py` | Train multi-class detector |
| `run_inference.py` | Run inference on images/videos/webcam |
| `verify_datasets.py` | Verify dataset structure and statistics |

### Utilities

| Script | Purpose |
|--------|---------|
| `tools/train_yolo_peace.py` | Train on peace gestures only (single-class) |
| `run_complete_workflow.sh` | Automated end-to-end workflow |

## 🎓 Usage Examples

### Train Multi-Class Detector

```bash
python train_combined_detector.py \
    --dataset combined_dataset/dataset.yaml \
    --model yolo11s.pt \
    --epochs 150 \
    --batch 16 \
    --device 0
```

### Run Inference on Images

```bash
python run_inference.py \
    --model combined_detector_training/multi_class_detector/weights/best.pt \
    --source test_image.jpg \
    --conf 0.25
```

### Webcam Demo

```bash
python run_inference.py \
    --model path/to/best.pt \
    --webcam \
    --conf 0.5
```

### Python API

```python
from ultralytics import YOLO

# Load model
model = YOLO('path/to/best.pt')

# Predict
results = model('image.jpg')

# Process results
for r in results:
    boxes = r.boxes
    for box in boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        print(f"Class {cls}: {conf:.2f}")
```

## 📊 Key Features

### ✅ Reduced Dataset Size
- Download only required classes from HaGRID
- **5-10GB** instead of 82GB full dataset
- Saves time and storage

### ✅ Multi-Source Dataset Merging
- Combine HaGRID, COCO, Open Images, Roboflow
- Automatic class ID remapping
- Preserves train/val/test splits

### ✅ Transfer Learning
- Start from YOLO11 pretrained weights
- Fine-tune on custom classes
- Faster convergence, better performance

### ✅ Production Ready
- Export to ONNX, TensorRT, TFLite, CoreML
- Real-time inference
- Easy deployment

## 📈 Performance

### Expected Results

| Metric | Value |
|--------|-------|
| **mAP50** | 0.85-0.92 |
| **mAP50-95** | 0.65-0.80 |
| **Inference Speed** | 5-20ms (GPU) |
| **Model Size** | 18MB (yolo11s) |

### Training Time (RTX 3090)

| Model | Epochs | Time |
|-------|--------|------|
| yolo11n | 100 | ~3 hours |
| yolo11s | 150 | ~5-7 hours |
| yolo11m | 200 | ~15-20 hours |

## 🔧 Requirements

### Hardware
- **GPU**: 8GB+ VRAM (16GB recommended)
- **RAM**: 16GB+ (32GB recommended)
- **Storage**: 50GB+ free space

### Software
```bash
pip install -r requirements_peace_training.txt
```

**Key dependencies:**
- ultralytics >= 8.3.0
- torch >= 2.0.0
- opencv-python >= 4.8.0

## 🗂️ Project Structure

```
.
├── README.md                          # This file
├── QUICKSTART.md                      # Quick start guide
├── README_COMBINED_DETECTOR.md        # Complete guide
├── README_PEACE_TRAINING.md           # Peace gestures guide
├── PROJECT_SUMMARY.md                 # Technical overview
│
├── download_hagrid_peace.py           # Download HaGRID subset
├── convert_hagrid_to_yolo.py          # Convert to YOLO format
├── download_traffic_datasets.py       # Traffic dataset guide
├── merge_datasets.py                  # Merge datasets
├── train_combined_detector.py         # Train multi-class
├── train_yolo_peace.py               # Train peace only
├── run_inference.py                   # Inference script
├── verify_datasets.py                 # Dataset verification
├── run_complete_workflow.sh           # Automated workflow
│
├── requirements_peace_training.txt    # Dependencies
│
├── hagrid_peace/                      # Downloaded HaGRID
├── yolo_peace_dataset/                # YOLO format gestures
├── traffic_data/                      # Traffic datasets
├── combined_dataset/                  # Merged dataset
└── combined_detector_training/        # Training results
    └── multi_class_detector/
        └── weights/
            ├── best.pt                # Best model
            └── last.pt                # Last checkpoint
```

## 🎯 Workflow

```mermaid
graph LR
    A[Download HaGRID<br/>Peace Gestures] --> B[Convert to<br/>YOLO Format]
    C[Download Traffic<br/>Datasets] --> D[Merge All<br/>Datasets]
    B --> D
    D --> E[Train Multi-Class<br/>Detector]
    E --> F[Validate &<br/>Export]
    F --> G[Deploy]
```

## 💡 Tips

1. **Start small**: Use `subsample` dataset and `yolo11n.pt` for quick experiments
2. **Monitor training**: Run `tensorboard --logdir combined_detector_training`
3. **Check data quality**: Use `verify_datasets.py` before training
4. **Adjust batch size**: Reduce if you get OOM errors
5. **Use GPU**: Training on CPU is 10-20x slower

## 🐛 Troubleshooting

### Out of Memory
```bash
python train_combined_detector.py --batch 8 --model yolo11n.pt
```

### Slow Download
```bash
python download_hagrid_peace.py --dataset_type subsample
```

### Missing Dependencies
```bash
pip install -r requirements_peace_training.txt --upgrade
```

### Dataset Errors
```bash
python verify_datasets.py --data_dir combined_dataset
```

See [README_COMBINED_DETECTOR.md](README_COMBINED_DETECTOR.md) for detailed troubleshooting.

## 📚 Resources

### Datasets
- [HaGRID Dataset](https://github.com/hukenovs/hagrid) - Hand gesture recognition
- [COCO Dataset](https://cocodataset.org/) - Object detection (stop signs)
- [Open Images](https://storage.googleapis.com/openimages/web/index.html) - Large-scale dataset
- [Roboflow Universe](https://universe.roboflow.com/) - Pre-formatted datasets

### Documentation
- [Ultralytics YOLO Docs](https://docs.ultralytics.com)
- [YOLO Training Guide](https://docs.ultralytics.com/modes/train/)
- [Model Export Guide](https://docs.ultralytics.com/modes/export/)

### Papers
- [HaGRIDv2 Paper](https://arxiv.org/abs/2412.01508)
- [YOLO11 Documentation](https://docs.ultralytics.com/models/yolo11/)

## 📄 License

- **Training Code**: MIT License
- **HaGRID Dataset**: [Creative Commons Attribution-ShareAlike 4.0](https://github.com/hukenovs/hagrid)
- **Ultralytics YOLO**: [AGPL-3.0](https://github.com/ultralytics/ultralytics) or Enterprise License
- **COCO Dataset**: [Creative Commons Attribution 4.0](https://cocodataset.org/#termsofuse)

## 🙏 Acknowledgments

- [Ultralytics](https://github.com/ultralytics/ultralytics) for YOLO framework
- [HaGRID Team](https://github.com/hukenovs/hagrid) for gesture dataset
- [COCO Team](https://cocodataset.org/) for object detection dataset
- [Open Images Team](https://storage.googleapis.com/openimages/web/index.html) for large-scale dataset

## 📞 Support

For help:
1. Check [QUICKSTART.md](QUICKSTART.md) for setup
2. Review [README_COMBINED_DETECTOR.md](README_COMBINED_DETECTOR.md) for details
3. See troubleshooting sections in documentation
4. Search [Ultralytics documentation](https://docs.ultralytics.com)

## 🚀 Next Steps

1. **Read [QUICKSTART.md](QUICKSTART.md)** for 5-minute setup
2. **Download datasets** using provided scripts
3. **Train your first model** with default settings
4. **Experiment** with different models and hyperparameters
5. **Deploy** your trained model

---

**Ready to start?** → [QUICKSTART.md](QUICKSTART.md)

**Need details?** → [README_COMBINED_DETECTOR.md](README_COMBINED_DETECTOR.md)

**Technical info?** → [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)



