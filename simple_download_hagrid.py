"""
Simple direct download script for HaGRID peace gestures.
Uses direct download links without complex dependencies.
"""

import os
import requests
import zipfile
from pathlib import Path
from tqdm import tqdm
import json


def download_file(url, destination):
    """Download file with progress bar."""
    print(f"Downloading from {url}")
    
    response = requests.get(url, stream=True)
    total_size = int(response.headers.get('content-length', 0))
    
    destination.parent.mkdir(parents=True, exist_ok=True)
    
    with open(destination, 'wb') as f, tqdm(
        desc=destination.name,
        total=total_size,
        unit='iB',
        unit_scale=True,
        unit_divisor=1024,
    ) as pbar:
        for chunk in response.iter_content(chunk_size=8192):
            size = f.write(chunk)
            pbar.update(size)
    
    print(f"Downloaded to {destination}")


def extract_zip(zip_path, extract_to):
    """Extract zip file."""
    print(f"Extracting {zip_path.name}...")
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)
    print(f"Extracted to {extract_to}")


def download_hagrid_subsample():
    """Download HaGRID subsample dataset (annotations + images)."""
    
    output_dir = Path("hagrid_peace_data")
    output_dir.mkdir(exist_ok=True)
    
    print("="*60)
    print("Downloading HaGRID Subsample Dataset")
    print("="*60)
    print(f"Output directory: {output_dir.absolute()}")
    
    # URLs for HaGRID subsample (these are the reduced versions)
    urls = {
        "annotations_train_val": "https://github.com/hukenovs/hagrid/releases/download/v2/ann_train_val.zip",
        "annotations_test": "https://github.com/hukenovs/hagrid/releases/download/v2/ann_test.zip",
        "subsample_train": "https://github.com/hukenovs/hagrid/releases/download/v2/subsample_train.zip",
        "subsample_val": "https://github.com/hukenovs/hagrid/releases/download/v2/subsample_val.zip",
        "subsample_test": "https://github.com/hukenovs/hagrid/releases/download/v2/subsample_test.zip",
    }
    
    # Download annotations
    print("\n" + "="*60)
    print("Step 1: Downloading Annotations")
    print("="*60)
    
    for name, url in list(urls.items())[:2]:  # Download annotations first
        dest = output_dir / f"{name}.zip"
        if not dest.exists():
            try:
                download_file(url, dest)
                extract_zip(dest, output_dir)
            except Exception as e:
                print(f"Error downloading {name}: {e}")
                print("You can manually download from:")
                print(f"  {url}")
    
    # Download subsample images
    print("\n" + "="*60)
    print("Step 2: Downloading Subsample Images")
    print("="*60)
    print("Note: This will download ~4-6 GB of images")
    
    for name, url in list(urls.items())[2:]:  # Download images
        dest = output_dir / f"{name}.zip"
        if not dest.exists():
            try:
                download_file(url, dest)
                extract_zip(dest, output_dir)
            except Exception as e:
                print(f"Error downloading {name}: {e}")
                print("You can manually download from:")
                print(f"  {url}")
    
    print("\n" + "="*60)
    print("Download Complete!")
    print("="*60)
    print(f"Data saved to: {output_dir.absolute()}")
    
    # Check what we got
    print("\nDownloaded files:")
    for item in output_dir.iterdir():
        if item.is_dir():
            num_files = len(list(item.rglob("*")))
            print(f"  {item.name}/  ({num_files} files)")
        else:
            size_mb = item.stat().st_size / (1024 * 1024)
            print(f"  {item.name}  ({size_mb:.1f} MB)")


if __name__ == "__main__":
    print("HaGRID Peace Gestures - Simple Downloader")
    print("\nThis will download the SUBSAMPLE dataset (~4-6 GB)")
    print("which includes ALL gestures (not just peace).")
    print("\nWe'll filter for peace gestures in the next step.")
    print("\nStarting download...")
    
    download_hagrid_subsample()
    print("\n" + "="*60)
    print("NEXT STEP:")
    print("="*60)
    print("Run: python convert_hagrid_to_yolo.py")
    print("     --hagrid_dir hagrid_peace_data")
    print("     --output_dir yolo_peace_dataset")
    print("     --gestures peace peace_inverted")

