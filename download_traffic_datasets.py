"""
Download and prepare stop sign and traffic cone datasets.
Uses COCO dataset (for stop signs) and custom traffic cone datasets.
"""

import os
import json
import shutil
import requests
from pathlib import Path
from tqdm import tqdm
from typing import List, Dict, Tuple
import argparse
import zipfile
import tarfile


class TrafficDatasetDownloader:
    """Download and prepare traffic sign and cone datasets."""
    
    def __init__(self, output_dir: str = "traffic_data"):
        """
        Initialize downloader.
        
        Args:
            output_dir: Directory to save datasets
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # COCO stop sign class ID
        self.coco_stop_sign_id = 13  # 'stop sign' in COCO dataset
        self.coco_parking_meter_id = 14  # Can also detect parking meters as traffic objects
    
    def download_file(self, url: str, destination: Path, desc: str = "Downloading"):
        """Download a file with progress bar."""
        try:
            response = requests.get(url, stream=True, timeout=30)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            destination.parent.mkdir(parents=True, exist_ok=True)
            
            with open(destination, 'wb') as f, tqdm(
                desc=desc,
                total=total_size,
                unit='iB',
                unit_scale=True,
                unit_divisor=1024,
            ) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    size = f.write(chunk)
                    pbar.update(size)
            
            return True
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            return False
    
    def extract_archive(self, archive_path: Path, extract_to: Path):
        """Extract zip or tar archive."""
        print(f"Extracting {archive_path.name}...")
        
        if archive_path.suffix == '.zip':
            with zipfile.ZipFile(archive_path, 'r') as zip_ref:
                zip_ref.extractall(extract_to)
        elif archive_path.suffix in ['.tar', '.gz', '.tgz']:
            with tarfile.open(archive_path, 'r:*') as tar_ref:
                tar_ref.extractall(extract_to)
        
        print(f"Extracted to {extract_to}")
    
    def download_coco_stop_signs(self):
        """
        Download COCO dataset and filter for stop signs.
        Note: This downloads annotations only. Images need to be downloaded separately.
        """
        print("\n" + "="*60)
        print("Downloading COCO Dataset (Stop Signs)")
        print("="*60)
        
        coco_dir = self.output_dir / "coco_stop_signs"
        coco_dir.mkdir(exist_ok=True)
        
        # COCO annotations URLs
        ann_urls = {
            'train': 'http://images.cocodataset.org/annotations/annotations_trainval2017.zip',
        }
        
        print("\nStep 1: Download COCO annotations")
        print("Note: Full COCO images are ~19GB. We'll provide a filtered download list.")
        
        ann_file = coco_dir / "annotations_trainval2017.zip"
        if not ann_file.exists():
            print("Downloading COCO annotations...")
            print("URL: http://images.cocodataset.org/annotations/annotations_trainval2017.zip")
            print("Size: ~241 MB")
            print("\nPlease download manually from: http://images.cocodataset.org/annotations/")
            print(f"Save to: {ann_file}")
        else:
            print(f"Annotations already downloaded: {ann_file}")
        
        return coco_dir
    
    def download_traffic_cone_dataset(self):
        """
        Download traffic cone dataset.
        Using Roboflow public datasets or custom sources.
        """
        print("\n" + "="*60)
        print("Downloading Traffic Cone Dataset")
        print("="*60)
        
        cone_dir = self.output_dir / "traffic_cones"
        cone_dir.mkdir(exist_ok=True)
        
        print("\nTraffic cone datasets available from:")
        print("1. Roboflow Universe: https://universe.roboflow.com/")
        print("   Search for 'traffic cone' datasets")
        print("\n2. Kaggle: https://www.kaggle.com/datasets")
        print("   Search for 'traffic cone detection'")
        print("\n3. Open Images Dataset V7")
        print("   Contains traffic cone annotations")
        
        # Option: Use Open Images Dataset
        print("\nWe'll use Open Images Dataset for traffic cones...")
        print("Class: Traffic cone (label: /m/01x3z)")
        
        return cone_dir
    
    def download_mapillary_traffic_signs(self):
        """
        Download Mapillary Traffic Sign Dataset.
        Contains various traffic signs including stop signs.
        """
        print("\n" + "="*60)
        print("Mapillary Traffic Sign Dataset")
        print("="*60)
        
        mapillary_dir = self.output_dir / "mapillary_signs"
        mapillary_dir.mkdir(exist_ok=True)
        
        print("\nMapillary Vistas Dataset includes traffic signs.")
        print("Download from: https://www.mapillary.com/dataset/vistas")
        print("\nNote: Requires registration and agreement to terms.")
        
        return mapillary_dir
    
    def create_download_instructions(self):
        """Create comprehensive download instructions."""
        instructions_file = self.output_dir / "DOWNLOAD_INSTRUCTIONS.md"
        
        content = """# Dataset Download Instructions

This guide helps you download stop sign and traffic cone datasets.

## Option 1: COCO Dataset (Stop Signs) - RECOMMENDED

### What you get:
- High-quality stop sign annotations
- ~1000-2000 stop sign images from COCO dataset
- Well-curated and verified annotations

### Steps:

1. **Download COCO 2017 annotations** (~241 MB):
   ```bash
   wget http://images.cocodataset.org/annotations/annotations_trainval2017.zip
   unzip annotations_trainval2017.zip -d coco_stop_signs/
   ```

2. **Download COCO 2017 train images** (~18 GB - we'll filter these):
   ```bash
   wget http://images.cocodataset.org/zips/train2017.zip
   ```
   
3. **Download COCO 2017 val images** (~1 GB):
   ```bash
   wget http://images.cocodataset.org/zips/val2017.zip
   ```

4. **Filter for stop signs only** (use provided script):
   ```bash
   python filter_coco_stop_signs.py
   ```

## Option 2: Roboflow Traffic Datasets - EASIEST

### Traffic Cones:

1. Go to https://universe.roboflow.com/
2. Search for "traffic cone detection"
3. Choose a dataset (e.g., "Traffic Cone Detection" with 1000+ images)
4. Download in YOLO format
5. Extract to `traffic_data/traffic_cones/`

**Recommended datasets:**
- Traffic Cone Detection by Roboflow (1.2k images)
- Construction Site Safety (includes cones)

### Stop Signs:

1. Go to https://universe.roboflow.com/
2. Search for "stop sign detection"
3. Choose a dataset (e.g., "Traffic Sign Detection" or "Road Signs")
4. Download in YOLO format
5. Extract to `traffic_data/stop_signs/`

**Recommended datasets:**
- Traffic Sign Detection (3k+ images)
- Road Signs - Stop Signs subset

## Option 3: Open Images Dataset V7

### Traffic Cones (/m/01x3z):

```bash
# Install OIDv4 toolkit
pip install git+https://github.com/EscVM/OIDv4_ToolKit.git

# Download traffic cone images
oidv4 downloader --classes "Traffic cone" --type_csv train --limit 2000
oidv4 downloader --classes "Traffic cone" --type_csv validation --limit 500
```

### Stop Signs (/m/015qff):

```bash
oidv4 downloader --classes "Stop sign" --type_csv train --limit 2000
oidv4 downloader --classes "Stop sign" --type_csv validation --limit 500
```

## Option 4: Quick Start with Ultralytics Datasets

Ultralytics provides curated datasets:

```bash
# This will auto-download when training
python train_combined_detector.py --dataset coco8.yaml
```

## Recommended Approach for Quick Start:

1. **Use Roboflow** (easiest, pre-formatted for YOLO)
   - Create free account
   - Download 2-3 datasets for each class
   - Already in YOLO format!

2. **Use our merge script** to combine with HaGRID:
   ```bash
   python merge_datasets.py \
       --hagrid yolo_peace_dataset \
       --traffic_cones path/to/cones \
       --stop_signs path/to/signs \
       --output combined_dataset
   ```

## Manual Dataset Sources:

### Stop Signs:
- COCO: Class 13 (stop sign)
- Open Images: /m/015qff
- LISA Traffic Sign Dataset
- German Traffic Sign Recognition Benchmark

### Traffic Cones:
- Open Images: /m/01x3z (Traffic cone)
- Construction Safety Dataset (various sources)
- Autonomous Driving datasets (KITTI, nuScenes)

## Verification:

After downloading, verify your dataset structure:

```
traffic_data/
├── stop_signs/
│   ├── images/
│   │   ├── train/
│   │   └── val/
│   └── labels/
│       ├── train/
│       └── val/
└── traffic_cones/
    ├── images/
    │   ├── train/
    │   └── val/
    └── labels/
        ├── train/
        └── val/
```

Run verification:
```bash
python verify_datasets.py --data_dir traffic_data
```

## Next Steps:

After downloading datasets:
1. Run the merge script to combine all datasets
2. Train your multi-class detector
3. Validate on test set

```bash
python merge_datasets.py
python train_combined_detector.py
```
"""
        
        with open(instructions_file, 'w') as f:
            f.write(content)
        
        print(f"\nDownload instructions saved to: {instructions_file}")
        return instructions_file


def main():
    parser = argparse.ArgumentParser(
        description="Download traffic sign and cone datasets"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="traffic_data",
        help="Output directory for datasets"
    )
    parser.add_argument(
        "--create_instructions",
        action="store_true",
        help="Create download instructions file"
    )
    
    args = parser.parse_args()
    
    downloader = TrafficDatasetDownloader(output_dir=args.output_dir)
    
    print("="*60)
    print("Traffic Dataset Downloader")
    print("="*60)
    print(f"Output directory: {downloader.output_dir.absolute()}")
    
    # Create instructions
    instructions_file = downloader.create_download_instructions()
    
    print("\n" + "="*60)
    print("IMPORTANT: Read the download instructions")
    print("="*60)
    print(f"Instructions: {instructions_file}")
    print("\nQuick recommendations:")
    print("1. EASIEST: Use Roboflow Universe (pre-formatted for YOLO)")
    print("2. BEST QUALITY: Use COCO for stop signs + Open Images for cones")
    print("3. FASTEST: Use small pre-filtered datasets from Kaggle")
    
    # Try to download COCO annotations
    print("\nAttempting to provide direct download links...")
    coco_dir = downloader.download_coco_stop_signs()
    cone_dir = downloader.download_traffic_cone_dataset()
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("1. Follow instructions in DOWNLOAD_INSTRUCTIONS.md")
    print("2. Download datasets using your preferred method")
    print("3. Run: python merge_datasets.py to combine all datasets")
    print("4. Run: python train_combined_detector.py to train")


if __name__ == "__main__":
    main()

