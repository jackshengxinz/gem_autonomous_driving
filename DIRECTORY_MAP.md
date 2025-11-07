# 📁 ECE484 YOLO - Directory Structure

## 🎯 Main Working Directory

```
C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\
```

**Always run commands from this directory!**

---

## 📂 Complete Directory Structure

```
ECE484_YoloV8/
│
├── 📜 scripts/                     ← ALL PYTHON SCRIPTS HERE
│   ├── download_hagrid_peace.py
│   ├── simple_download_hagrid.py  ⏳ Currently downloading data
│   ├── convert_hagrid_to_yolo.py
│   ├── download_traffic_datasets.py
│   ├── merge_datasets.py
│   ├── train_combined_detector.py
│   ├── train_yolo_peace.py
│   ├── run_inference.py
│   ├── verify_datasets.py
│   ├── example_usage.py
│   └── download_hagrid_subset.py
│
├── 📊 data/                        ← ALL DATA STORED HERE ⭐
│   ├── hagrid_peace_data/         ⏳ DOWNLOADING (4-6 GB)
│   │   ├── annotations_test.zip
│   │   ├── annotations_train_val.zip
│   │   ├── subsample_test.zip
│   │   ├── subsample_train.zip
│   │   └── subsample_val.zip
│   │
│   ├── hagrid_peace/              ✅ HaGRID repository
│   │   └── hagrid_repo/
│   │
│   ├── [After conversion] yolo_peace_dataset/
│   │   ├── images/
│   │   │   ├── train/
│   │   │   ├── val/
│   │   │   └── test/
│   │   ├── labels/
│   │   │   ├── train/
│   │   │   ├── val/
│   │   │   └── test/
│   │   └── dataset.yaml
│   │
│   ├── [Manual download] traffic_data/
│   │   ├── stop_signs/
│   │   │   ├── images/
│   │   │   └── labels/
│   │   └── traffic_cones/
│   │       ├── images/
│   │       └── labels/
│   │
│   └── [After merge] combined_dataset/
│       ├── images/
│       ├── labels/
│       └── dataset.yaml
│
├── 📚 docs/                        ← ALL DOCUMENTATION HERE
│   ├── README.md                   (Main overview)
│   ├── README_MAIN.md              (Project structure)
│   ├── QUICKSTART.md               (5-minute guide)
│   ├── README_COMBINED_DETECTOR.md (Complete guide)
│   ├── README_PEACE_TRAINING.md    (Peace gestures)
│   ├── PROJECT_SUMMARY.md          (Technical details)
│   ├── DOWNLOAD_GUIDE.md           (Download help)
│   ├── CURRENT_STATUS.md           (Current status)
│   ├── requirements_peace_training.txt (Dependencies)
│   └── run_complete_workflow.sh    (Bash automation)
│
├── 🎯 models/                      ← TRAINED MODELS WILL GO HERE
│   └── [After training] combined_detector_training/
│       └── multi_class_detector/
│           ├── weights/
│           │   ├── best.pt         (Best model checkpoint)
│           │   └── last.pt         (Last checkpoint)
│           ├── results.png
│           └── confusion_matrix.png
│
├── 📈 results/                     ← INFERENCE RESULTS WILL GO HERE
│   └── [After inference] predictions/
│
└── 🚀 ultralytics/                 ← YOLO Framework (don't modify)
    └── [YOLO source code]
```

---

## 🎯 DATA LOCATION - MOST IMPORTANT! ⭐

### Your data is stored in:

```
C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\data\
```

### Current Data Status:

1. **hagrid_peace_data/** - ⏳ **DOWNLOADING NOW** (~4-6 GB)
   - Location: `data/hagrid_peace_data/`
   - Contains: 5 zip files (currently 0 MB each, download in progress)
   - Expected size: 4-6 GB when complete

2. **hagrid_peace/** - ✅ Ready
   - Location: `data/hagrid_peace/hagrid_repo/`
   - Contains: HaGRID repository clone

3. **yolo_peace_dataset/** - ⏳ Not created yet (next step)
   - Will be at: `data/yolo_peace_dataset/`
   - Created by: `scripts/convert_hagrid_to_yolo.py`

4. **traffic_data/** - ⏳ Manual download needed
   - Will be at: `data/traffic_data/`
   - Download from: Roboflow Universe

5. **combined_dataset/** - ⏳ Not created yet (final step)
   - Will be at: `data/combined_dataset/`
   - Created by: `scripts/merge_datasets.py`

---

## 🔧 Updated Commands (Use These!)

### Check Download Progress

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"

python -c "
from pathlib import Path
data_dir = Path('data/hagrid_peace_data')
if data_dir.exists():
    total = 0
    for f in data_dir.glob('*.zip'):
        size = f.stat().st_size / (1024*1024)
        total += size
        status = '✓' if size > 10 else '⏳'
        print(f'{status} {f.name}: {size:.1f} MB')
    print(f'\nTotal: {total:.1f} MB / ~4000-6000 MB expected')
else:
    print('Data directory not found')
"
```

### Step 1: Extract Archives (When download completes)

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"

python -c "
import zipfile
from pathlib import Path

data_dir = Path('data/hagrid_peace_data')
for zip_file in data_dir.glob('*.zip'):
    print(f'Extracting {zip_file.name}...')
    with zipfile.ZipFile(zip_file, 'r') as zip_ref:
        zip_ref.extractall(data_dir)
print('All extracted!')
"
```

### Step 2: Convert to YOLO Format

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"

python scripts/convert_hagrid_to_yolo.py `
    --hagrid_dir data/hagrid_peace_data `
    --output_dir data/yolo_peace_dataset `
    --gestures peace peace_inverted
```

### Step 3: Merge Datasets

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"

python scripts/merge_datasets.py `
    --hagrid data/yolo_peace_dataset `
    --stop_signs data/traffic_data/stop_signs `
    --traffic_cones data/traffic_data/traffic_cones `
    --output data/combined_dataset
```

### Step 4: Train Model

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"

python scripts/train_combined_detector.py `
    --dataset data/combined_dataset/dataset.yaml `
    --model yolo11s.pt `
    --epochs 150 `
    --batch 16 `
    --device 0 `
    --project models `
    --name combined_detector
```

### Step 5: Run Inference

```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"

python scripts/run_inference.py `
    --model models/combined_detector/weights/best.pt `
    --source test.jpg `
    --output results
```

---

## 📍 Quick Navigation

### To see your data:
```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\data"
dir
```

### To see your scripts:
```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\scripts"
dir
```

### To see documentation:
```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\docs"
dir
```

---

## 💾 Disk Space Requirements

| Directory | Current Size | Final Size |
|-----------|-------------|------------|
| `data/hagrid_peace_data/` | ⏳ ~0 MB | ~4-6 GB |
| `data/yolo_peace_dataset/` | Not created | ~2-3 GB |
| `data/traffic_data/` | Not created | ~3-5 GB |
| `data/combined_dataset/` | Not created | ~5-8 GB |
| `models/` | Not created | ~100-500 MB |
| **TOTAL** | **~0 GB** | **~15-20 GB** |

---

## ⚡ Quick Reference Card

```
┌─────────────────────────────────────────────────────────────┐
│  ECE484 YOLO - Quick Reference                              │
├─────────────────────────────────────────────────────────────┤
│  Working Dir: C:\Users\13652\OneDrive\桌面\ECE484_yolo\    │
│              ECE484_YoloV8\                                 │
│                                                             │
│  📊 DATA:     data/                          ⭐ IMPORTANT  │
│  📜 SCRIPTS:  scripts/                                      │
│  📚 DOCS:     docs/                                         │
│  🎯 MODELS:   models/                                       │
│  📈 RESULTS:  results/                                      │
│                                                             │
│  Current Status:                                            │
│  ⏳ Downloading HaGRID data to data/hagrid_peace_data/     │
│                                                             │
│  Next Steps:                                                │
│  1. Wait for download (check: data/hagrid_peace_data/)     │
│  2. Extract archives                                        │
│  3. Run: scripts/convert_hagrid_to_yolo.py                 │
│  4. Download traffic datasets to data/traffic_data/        │
│  5. Run: scripts/merge_datasets.py                         │
│  6. Run: scripts/train_combined_detector.py                │
└─────────────────────────────────────────────────────────────┘
```

---

## 🎯 THE MOST IMPORTANT PATH TO REMEMBER:

### 📊 ALL YOUR DATA IS HERE:

```
C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\data\
```

**This single directory contains:**
- ✅ Downloaded HaGRID data (downloading now)
- ✅ Converted YOLO datasets (after conversion)
- ✅ Traffic datasets (after manual download)
- ✅ Final merged dataset (after merge)

---

**Always navigate to the main directory first:**
```bash
cd "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8"
```

Then access data, scripts, or docs from there!

