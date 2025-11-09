# Data Download Guide

## Current Status: HaGRID Download Started! ✅

The HaGRID subsample dataset is currently downloading in the background (~4-6 GB).

## What's Being Downloaded

### HaGRID Subsample Dataset
- **Size**: ~4-6 GB (instead of full 82 GB!)
- **Content**: Subsample of hand gesture images including:
  - peace
  - peace_inverted  
  - (and other gestures we'll filter out)
- **Splits**: train, val, test
- **Location**: `hagrid_peace_data/`

## Next Steps After HaGRID Download Completes

### Step 1: Verify HaGRID Download

```bash
python -c "from pathlib import Path; p = Path('hagrid_peace_data'); print(f'Downloaded: {list(p.glob(\"*\"))}')"
```

### Step 2: Convert to YOLO Format (Filter for Peace Gestures Only)

```bash
python tools/convert_hagrid_to_yolo.py \
    --hagrid_dir hagrid_peace_data \
    --output_dir yolo_peace_dataset \
    --gestures peace peace_inverted
```

This will:
- Extract ONLY peace and peace_inverted gestures
- Convert from HaGRID COCO format → YOLO format
- Create proper directory structure
- Generate dataset.yaml config

## Download Traffic Datasets (Stop Signs & Cones)

You have 3 options:

### Option 1: Roboflow Universe (EASIEST - Recommended)

1. Visit https://universe.roboflow.com/
2. Search for "stop sign detection"
3. Find a dataset with 1000+ images
4. Download in **YOLO v8 format**
5. Extract to `traffic_data/stop_signs/`

6. Repeat for "traffic cone detection"
7. Download in **YOLO v8 format**  
8. Extract to `traffic_data/traffic_cones/`

**Recommended datasets:**
- Stop Signs: "Traffic Sign Detection" or "Road Signs Dataset"
- Traffic Cones: "Traffic Cone Detection" or "Construction Safety"

### Option 2: Use COCO Dataset (Stop Signs Only)

COCO has stop signs (class 13). We can provide a filtering script:

```bash
# Download COCO
wget http://images.cocodataset.org/annotations/annotations_trainval2017.zip
wget http://images.cocodataset.org/zips/train2017.zip  # 18GB
wget http://images.cocodataset.org/zips/val2017.zip    # 1GB

# Filter for stop signs only (script coming)
```

### Option 3: Open Images Dataset

```bash
# Install OID toolkit
pip install oidv4-toolkit

# Download stop signs
oidv4 downloader --classes "Stop sign" --type_csv train --limit 2000

# Download traffic cones  
oidv4 downloader --classes "Traffic cone" --type_csv train --limit 2000
```

## Quick Reference: Dataset Locations

```
ECE484_yolo/
├── hagrid_peace_data/          # HaGRID download (downloading now!)
│   ├── ann_train_val/
│   ├── ann_test/
│   ├── subsample_train/
│   ├── subsample_val/
│   └── subsample_test/
│
├── yolo_peace_dataset/         # After conversion (Step 2)
│   ├── images/
│   ├── labels/
│   └── dataset.yaml
│
└── traffic_data/               # Manual download
    ├── stop_signs/
    │   ├── images/
    │   └── labels/
    └── traffic_cones/
        ├── images/
        └── labels/
```

## Estimated Timeline

1. **HaGRID Download**: 20-60 minutes (depending on internet speed) - **IN PROGRESS** ✅
2. **Convert to YOLO**: 5-10 minutes
3. **Download Traffic Datasets**: 10-30 minutes (Roboflow) or 1-2 hours (COCO/OID)
4. **Merge Datasets**: 2-5 minutes
5. **Training**: 5-7 hours (yolo11s, 150 epochs, RTX 3090)

## Check Download Progress

Run this to see what's been downloaded so far:

```bash
python -c "
from pathlib import Path
import os

data_dir = Path('hagrid_peace_data')
if data_dir.exists():
    print('HaGRID data directory exists!')
    for item in data_dir.iterdir():
        if item.is_dir():
            num_files = len(list(item.rglob('*')))
            print(f'  {item.name}/  - {num_files} files')
        else:
            size_mb = item.stat().st_size / (1024 * 1024)
            print(f'  {item.name}  - {size_mb:.1f} MB')
else:
    print('Download in progress... check back in a few minutes')
"
```

## Troubleshooting

### Download Failed / Interrupted

If the download fails, you can manually download from HaGRID GitHub releases:

1. Go to: https://github.com/hukenovs/hagrid/releases
2. Download these files:
   - `ann_train_val.zip`
   - `ann_test.zip`
   - `subsample_train.zip`
   - `subsample_val.zip`
   - `subsample_test.zip`
3. Extract all to `hagrid_peace_data/`

### Slow Download

- The subsample dataset is ~4-6 GB, so it will take time
- You can start with just train split to begin experimenting
- Full dataset (550k images) is ~40 GB if you need it later

## While You Wait...

You can prepare for the next steps:

1. **Read the documentation**:
   - `QUICKSTART.md` - Overview
   - `README_COMBINED_DETECTOR.md` - Detailed guide

2. **Set up Roboflow account** (if using Option 1):
   - Visit https://universe.roboflow.com/
   - Create free account
   - Browse available datasets

3. **Check your GPU**:
```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}'); print(f'GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}')"
```

## Summary

✅ **HaGRID download started** (background process)  
⏳ **Waiting for download to complete** (~20-60 minutes)  
📋 **Next**: Convert to YOLO format  
📋 **Then**: Download traffic datasets  
📋 **Finally**: Merge and train!

---

**Monitor progress**: Check the `hagrid_peace_data/` directory periodically



