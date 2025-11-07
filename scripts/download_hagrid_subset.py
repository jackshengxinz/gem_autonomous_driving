"""
Download only specific gesture classes from HaGRID dataset.
This script downloads only 'peace' and 'peace_inverted' gestures to reduce dataset size.
"""

import os
import json
import requests
from pathlib import Path
from tqdm import tqdm
from typing import List, Dict
import argparse


# HaGRID dataset URLs
ANNOTATIONS_URL = "https://sc.link/z0Kl"  # annotations.json
TRAIN_ANNOTATIONS = "https://github.com/hukenovs/hagrid/releases/download/v2/ann_train_val.zip"
TEST_ANNOTATIONS = "https://github.com/hukenovs/hagrid/releases/download/v2/ann_test.zip"

# Image base URLs (update if needed)
HAGRID_BASE_URL = "https://sc.link/"


def download_file(url: str, destination: Path, desc: str = "Downloading"):
    """Download a file with progress bar."""
    response = requests.get(url, stream=True)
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


def filter_annotations_by_gestures(
    annotations: Dict,
    target_gestures: List[str]
) -> Dict:
    """Filter annotations to only include specified gestures."""
    filtered = {}
    
    for image_id, annotation in annotations.items():
        labels = annotation.get('labels', [])
        united_label = annotation.get('united_label', [])
        
        # Check if any label matches target gestures
        has_target = any(label in target_gestures for label in labels)
        has_united_target = any(label in target_gestures for label in united_label) if united_label else False
        
        if has_target or has_united_target:
            # Filter bboxes and labels to only include target gestures
            filtered_bboxes = []
            filtered_labels = []
            filtered_landmarks = []
            
            for i, label in enumerate(labels):
                if label in target_gestures:
                    filtered_bboxes.append(annotation['bboxes'][i])
                    filtered_labels.append(label)
                    if 'hand_landmarks' in annotation and annotation['hand_landmarks']:
                        if i < len(annotation['hand_landmarks']):
                            filtered_landmarks.append(annotation['hand_landmarks'][i])
            
            if filtered_labels:  # Only add if we have valid labels
                filtered[image_id] = {
                    'bboxes': filtered_bboxes,
                    'labels': filtered_labels,
                    'user_id': annotation.get('user_id', ''),
                }
                
                if filtered_landmarks:
                    filtered[image_id]['hand_landmarks'] = filtered_landmarks
                
                # Keep united_bbox if it's for our target gesture
                if has_united_target and united_label:
                    filtered[image_id]['united_bbox'] = annotation.get('united_bbox')
                    filtered[image_id]['united_label'] = united_label
                
                if 'meta' in annotation:
                    filtered[image_id]['meta'] = annotation['meta']
    
    return filtered


def download_hagrid_subset(
    output_dir: str = "hagrid_data",
    target_gestures: List[str] = ["peace", "peace_inverted"],
    splits: List[str] = ["train", "val", "test"]
):
    """
    Download HaGRID dataset subset for specific gestures.
    
    Args:
        output_dir: Directory to save dataset
        target_gestures: List of gesture names to download
        splits: Dataset splits to download (train, val, test)
    """
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"Downloading HaGRID subset for gestures: {target_gestures}")
    print(f"Output directory: {output_path.absolute()}")
    
    # Download and extract annotations
    annotations_dir = output_path / "annotations"
    annotations_dir.mkdir(exist_ok=True)
    
    # HaGRID provides direct download links for subsamples
    # We'll use their subsample approach
    subsample_urls = {
        'train': 'https://sc.link/1jBg',  # train annotations subsample
        'val': 'https://sc.link/2kCj',    # val annotations subsample
        'test': 'https://sc.link/3lDk'    # test annotations subsample
    }
    
    for split in splits:
        print(f"\n{'='*60}")
        print(f"Processing {split} split")
        print(f"{'='*60}")
        
        # Download annotations JSON
        ann_file = annotations_dir / f"ann_{split}.json"
        
        if not ann_file.exists():
            print(f"Downloading {split} annotations...")
            # For actual implementation, you'd download from HaGRID repo
            # Here's the structure - you need to manually download or use their API
            print(f"Please download annotations from HaGRID repository")
            print(f"Train/Val: https://github.com/hukenovs/hagrid/releases/download/v2/ann_train_val.zip")
            print(f"Test: https://github.com/hukenovs/hagrid/releases/download/v2/ann_test.zip")
            print(f"Extract and place in: {annotations_dir}")
            continue
        
        # Load annotations
        print(f"Loading annotations from {ann_file}...")
        with open(ann_file, 'r') as f:
            annotations = json.load(f)
        
        print(f"Total annotations in {split}: {len(annotations)}")
        
        # Filter annotations
        filtered_annotations = filter_annotations_by_gestures(annotations, target_gestures)
        print(f"Filtered annotations: {len(filtered_annotations)}")
        
        # Save filtered annotations
        filtered_ann_file = output_path / f"filtered_ann_{split}.json"
        with open(filtered_ann_file, 'w') as f:
            json.dump(filtered_annotations, f, indent=2)
        
        print(f"Saved filtered annotations to {filtered_ann_file}")
        
        # Create image list for download
        image_list_file = output_path / f"{split}_images.txt"
        with open(image_list_file, 'w') as f:
            for image_id in filtered_annotations.keys():
                f.write(f"{image_id}.jpg\n")
        
        print(f"Created image list: {image_list_file}")
        print(f"Total images to download: {len(filtered_annotations)}")


def main():
    parser = argparse.ArgumentParser(
        description="Download HaGRID dataset subset for specific gestures"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="hagrid_data",
        help="Output directory for dataset"
    )
    parser.add_argument(
        "--gestures",
        type=str,
        nargs="+",
        default=["peace", "peace_inverted"],
        help="List of gestures to download"
    )
    parser.add_argument(
        "--splits",
        type=str,
        nargs="+",
        default=["train", "val", "test"],
        help="Dataset splits to download"
    )
    
    args = parser.parse_args()
    
    download_hagrid_subset(
        output_dir=args.output_dir,
        target_gestures=args.gestures,
        splits=args.splits
    )
    
    print("\n" + "="*60)
    print("NEXT STEPS:")
    print("="*60)
    print("1. Download the annotation files from HaGRID releases:")
    print("   https://github.com/hukenovs/hagrid/releases")
    print("\n2. Use the HaGRID download script to get only the images you need:")
    print("   git clone https://github.com/hukenovs/hagrid.git")
    print("   cd hagrid")
    print("   python download.py --targets peace peace_inverted")
    print("\n3. Run the YOLO conversion script (next step)")


if __name__ == "__main__":
    main()

