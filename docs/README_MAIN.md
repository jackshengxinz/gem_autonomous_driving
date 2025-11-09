# ECE484 YOLO Multi-Class Detector

> Fine-tune YOLO models for detecting **peace gestures**, **stop signs**, and **traffic cones**

## 📁 Project Structure

```
ECE484_YoloV8/
├── 📄 Training Scripts
│   ├── tools/download_hagrid_peace.py         # Download HaGRID gestures
│   ├── tools/simple_download_hagrid.py        # Simple alternative downloader
│   ├── tools/convert_hagrid_to_yolo.py        # Convert to YOLO format
│   ├── tools/download_traffic_datasets.py     # Traffic dataset guide
│   ├── tools/merge_datasets.py                # Merge multiple datasets
│   ├── train_combined_detector.py       # Train 4-class detector
│   ├── tools/train_yolo_peace.py             # Train peace-only detector
│   ├── run_inference.py                 # Run predictions
│   ├── tools/verify_datasets.py               # Verify dataset structure
│   └── tools/example_usage.py                 # Usage examples
│
├── 📚 Documentation
│   ├── README.md                        # Main overview
│   ├── QUICKSTART.md                    # 5-minute quick start
│   ├── README_COMBINED_DETECTOR.md      # Complete guide
│   ├── README_PEACE_TRAINING.md         # Peace gestures guide
│   ├── PROJECT_SUMMARY.md               # Technical details
│   └── DOWNLOAD_GUIDE.md                # Download instructions
│
├── 📦 Data Directories
│   ├── hagrid_peace/                    # HaGRID repo clone
│   ├── hagrid_peace_data/               # Downloaded data (zips)
│   ├── yolo_peace_dataset/              # YOLO format (after conversion)
│   ├── traffic_data/                    # Traffic datasets (manual)
│   └── combined_dataset/                # Merged dataset (after merge)
│
├── 🎯 Training Results
│   └── combined_detector_training/      # Model checkpoints & logs
│
├── ⚙️ Configuration
│   ├── requirements_peace_training.txt  # Python dependencies
│   └── run_complete_workflow.sh         # Automated workflow
│
└── 🚀 Ultralytics YOLO
    └── ultralytics/                     # YOLO framework
```

## 🎯 Quick Start

### 1. Install Dependencies

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"
pip install -r requirements_peace_training.txt
```

### 2. Download HaGRID Data (Already Started!)

The download has already been initiated. Check progress:

```bash
python -c "from pathlib import Path; print([x.name for x in Path('hagrid_peace_data').glob('*')] if Path('hagrid_peace_data').exists() else 'Still downloading...')"
```

### 3. Convert to YOLO Format

Once download completes (you'll see 5 .zip files in `hagrid_peace_data/`), extract and convert:

```bash
# First extract the zips
python -c "import zipfile; from pathlib import Path; [zipfile.ZipFile(z).extractall('hagrid_peace_data') for z in Path('hagrid_peace_data').glob('*.zip')]"

# Then convert to YOLO format
python tools/convert_hagrid_to_yolo.py \
    --hagrid_dir hagrid_peace_data \
    --output_dir yolo_peace_dataset \
    --gestures peace peace_inverted
```

### 4. Download Traffic Datasets

**Option A: Roboflow Universe (Easiest)**
1. Visit https://universe.roboflow.com/
2. Search "stop sign detection" → Download YOLO format
3. Search "traffic cone detection" → Download YOLO format
4. Extract to `traffic_data/stop_signs/` and `traffic_data/traffic_cones/`

**Option B: See DOWNLOAD_GUIDE.md for other options**

### 5. Merge Datasets

```bash
python tools/merge_datasets.py \
    --hagrid yolo_peace_dataset \
    --stop_signs traffic_data/stop_signs \
    --traffic_cones traffic_data/traffic_cones \
    --output combined_dataset
```

### 6. Train!

```bash
python train_combined_detector.py \
    --dataset combined_dataset/dataset.yaml \
    --model yolo11s.pt \
    --epochs 150 \
    --batch 16 \
    --device 0
```

### 7. Run Inference

```bash
python scripts/run_inference.py \
    --model combined_detector_training/multi_class_detector/weights/best.pt \
    --source test_image.jpg
```

## 📊 Current Status

✅ **HaGRID download started**  
⏳ **Waiting for download to complete** (~4-6 GB, 20-60 minutes)  
📋 **Next**: Convert to YOLO format  
📋 **Then**: Download traffic datasets  
📋 **Finally**: Merge and train

## 📚 Documentation

- **New here?** → Start with `QUICKSTART.md`
- **Need details?** → Read `README_COMBINED_DETECTOR.md`
- **Downloading data?** → Check `DOWNLOAD_GUIDE.md`
- **Technical info?** → See `PROJECT_SUMMARY.md`

## 🎓 What This Does

Trains a single YOLO model to detect **4 classes**:
- ✌️ **peace** - Peace hand gesture
- 🖖 **peace_inverted** - Inverted peace gesture
- 🛑 **stop_sign** - Traffic stop signs
- 🚧 **traffic_cone** - Traffic/construction cones

## 💡 Key Features

✅ **Reduced dataset size** - Download only peace gestures (5-10GB vs 82GB)  
✅ **Multi-class detection** - Train one model for all classes  
✅ **Transfer learning** - Fine-tune from YOLO11 pretrained weights  
✅ **Production ready** - Export to ONNX, TensorRT, TFLite  
✅ **Easy inference** - Simple scripts for images, videos, webcam  

## 🔧 Requirements

- **GPU**: 8GB+ VRAM (16GB recommended)
- **RAM**: 16GB+ (32GB recommended)
- **Storage**: 50GB+ free space
- **Python**: 3.8+
- **CUDA**: 11.8+ (for GPU training)

## 📈 Expected Results

- **mAP50**: 0.85-0.92
- **Training time**: 5-7 hours (yolo11s, RTX 3090)
- **Inference**: 5-20ms per image (GPU)
- **Model size**: 18MB (yolo11s)

## 🚀 Next Steps

1. ✅ **Data download initiated** - Wait for completion
2. **Extract archives** - Unzip downloaded files
3. **Convert to YOLO** - Run converter script
4. **Download traffic data** - Get stop signs & cones
5. **Merge datasets** - Combine all data
6. **Train model** - Fine-tune YOLO
7. **Run inference** - Test your model

## 📞 Getting Help

- **Read** `QUICKSTART.md` for step-by-step guide
- **Check** `DOWNLOAD_GUIDE.md` for download issues
- **Review** `README_COMBINED_DETECTOR.md` for troubleshooting
- **See** `tools/example_usage.py` for code examples

---

**Working directory**: `C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8`

All scripts should be run from this directory!


