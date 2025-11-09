"""
Prepare gesture dataset (like gesture) from HaGRID format.
Downloads annotations if needed and converts to YOLO format.
"""

import json
import shutil
from pathlib import Path
from tqdm import tqdm
import argparse
from sklearn.model_selection import train_test_split
import requests
import zipfile
from typing import Dict, List, Tuple


def download_hagrid_annotations(output_dir: Path):
    """Download HaGRID annotation files if they don't exist."""
    print("="*60)
    print("DOWNLOADING HAGRID ANNOTATIONS")
    print("="*60)
    
    annotations_dir = output_dir / "annotations"
    annotations_dir.mkdir(parents=True, exist_ok=True)
    
    urls = {
        "ann_train_val": "https://github.com/hukenovs/hagrid/releases/download/v2/ann_train_val.zip",
        "ann_test": "https://github.com/hukenovs/hagrid/releases/download/v2/ann_test.zip",
    }
    
    annotation_files = {}
    
    for name, url in urls.items():
        zip_path = annotations_dir / f"{name}.zip"
        json_path = annotations_dir / f"{name}.json"
        
        if json_path.exists():
            print(f"  Found existing: {json_path.name}")
            annotation_files[name] = json_path
            continue
        
        if not zip_path.exists():
            print(f"  Downloading {name}...")
            try:
                response = requests.get(url, stream=True, timeout=30)
                response.raise_for_status()
                
                total_size = int(response.headers.get('content-length', 0))
                with open(zip_path, 'wb') as f, tqdm(
                    desc=f"    Downloading {name}",
                    total=total_size,
                    unit='B',
                    unit_scale=True,
                    unit_divisor=1024,
                ) as pbar:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            pbar.update(len(chunk))
                
                print(f"    Downloaded: {zip_path}")
            except Exception as e:
                print(f"    ERROR downloading {name}: {e}")
                print(f"    Please manually download from: {url}")
                print(f"    Extract and place JSON file in: {annotations_dir}")
                continue
        
        # Extract zip
        if zip_path.exists():
            print(f"  Extracting {zip_path.name}...")
            try:
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(annotations_dir)
                
                # Find the JSON file
                extracted_json = list(annotations_dir.glob("*.json"))
                if extracted_json:
                    # Rename if needed
                    if not json_path.exists():
                        extracted_json[0].rename(json_path)
                    annotation_files[name] = json_path
                    print(f"    Extracted: {json_path.name}")
            except Exception as e:
                print(f"    ERROR extracting: {e}")
    
    return annotation_files


def filter_annotations_for_gesture(
    annotations: Dict,
    target_gesture: str = "like"
) -> Dict:
    """Filter annotations to only include target gesture."""
    filtered = {}
    
    for image_id, ann in annotations.items():
        labels = ann.get('labels', [])
        
        # Check if target gesture is in labels
        if target_gesture in labels:
            # Keep only the target gesture
            gesture_indices = [i for i, label in enumerate(labels) if label == target_gesture]
            
            filtered_labels = [labels[i] for i in gesture_indices]
            filtered_bboxes = [ann.get('bboxes', [])[i] for i in gesture_indices]
            
            filtered[image_id] = {
                'labels': filtered_labels,
                'bboxes': filtered_bboxes
            }
    
    return filtered


def convert_bbox_to_yolo(
    bbox: List[float],
    img_width: int = 1920,
    img_height: int = 1080
) -> Tuple[float, float, float, float]:
    """
    Convert HaGRID bbox [x, y, w, h] (normalized) to YOLO format.
    YOLO format: [x_center, y_center, width, height] (normalized)
    """
    x_left, y_top, width, height = bbox
    
    # Calculate center coordinates
    x_center = x_left + width / 2
    y_center = y_top + height / 2
    
    return x_center, y_center, width, height


def prepare_gesture_dataset(
    gesture_images_dir: str,
    output_dir: str,
    gesture_name: str = "like",
    class_id: int = 0,
    download_annotations: bool = True
):
    """
    Prepare gesture dataset from HaGRID format images.
    
    Args:
        gesture_images_dir: Directory containing gesture images (like/)
        output_dir: Output directory for YOLO format dataset
        gesture_name: Name of the gesture (e.g., "like")
        class_id: Class ID to use in YOLO format
        download_annotations: Whether to download HaGRID annotations
    """
    gesture_path = Path(gesture_images_dir)
    output_path = Path(output_dir)
    
    if not gesture_path.exists():
        raise FileNotFoundError(f"Gesture images directory not found: {gesture_path}")
    
    # Find images
    like_dir = gesture_path / "like" if (gesture_path / "like").exists() else gesture_path
    images = sorted(list(like_dir.glob("*.jpg")) + list(like_dir.glob("*.png")))
    
    print(f"\n{'='*60}")
    print(f"PREPARING GESTURE DATASET: {gesture_name.upper()}")
    print(f"{'='*60}")
    print(f"Source images: {len(images)}")
    print(f"Output directory: {output_path.absolute()}")
    
    # Download annotations if needed
    annotation_files = {}
    if download_annotations:
        temp_ann_dir = output_path.parent / "temp_annotations"
        annotation_files = download_hagrid_annotations(temp_ann_dir)
    
    # Load and filter annotations
    all_annotations = {}
    
    if annotation_files:
        print(f"\n{'='*60}")
        print("LOADING AND FILTERING ANNOTATIONS")
        print(f"{'='*60}")
        
        # Load train/val annotations
        if "ann_train_val" in annotation_files:
            with open(annotation_files["ann_train_val"], 'r') as f:
                train_val_ann = json.load(f)
                print(f"  Loaded train/val annotations: {len(train_val_ann)} images")
                all_annotations.update(train_val_ann)
        
        # Load test annotations
        if "ann_test" in annotation_files:
            with open(annotation_files["ann_test"], 'r') as f:
                test_ann = json.load(f)
                print(f"  Loaded test annotations: {len(test_ann)} images")
                all_annotations.update(test_ann)
        
        # Filter for target gesture
        filtered_annotations = filter_annotations_for_gesture(
            all_annotations,
            target_gesture=gesture_name
        )
        print(f"  Filtered for '{gesture_name}' gesture: {len(filtered_annotations)} images")
    else:
        print(f"\n{'='*60}")
        print("WARNING: No annotations found!")
        print(f"{'='*60}")
        print("Creating full-image bounding boxes (assuming images contain only gesture)")
        print("This is a fallback option - annotations are recommended!")
        
        # Create full-image annotations as fallback
        filtered_annotations = {}
        for img in images:
            image_id = img.stem
            # Full image bbox: [x=0, y=0, width=1, height=1]
            filtered_annotations[image_id] = {
                'labels': [gesture_name],
                'bboxes': [[0.0, 0.0, 1.0, 1.0]]  # Full image
            }
    
    # Match images with annotations
    matched_images = []
    for img in images:
        image_id = img.stem
        if image_id in filtered_annotations:
            matched_images.append((img, image_id))
    
    print(f"\nMatched images with annotations: {len(matched_images)}")
    
    if len(matched_images) == 0:
        raise ValueError("No images matched with annotations! Check image IDs.")
    
    # Split dataset
    image_paths = [img for img, _ in matched_images]
    train_images, temp_images = train_test_split(
        image_paths,
        test_size=0.3,
        random_state=42
    )
    val_images, test_images = train_test_split(
        temp_images,
        test_size=0.33,  # 10% of total
        random_state=42
    )
    
    print(f"\nDataset splits:")
    print(f"  Train: {len(train_images)} ({len(train_images)/len(matched_images)*100:.1f}%)")
    print(f"  Val: {len(val_images)} ({len(val_images)/len(matched_images)*100:.1f}%)")
    print(f"  Test: {len(test_images)} ({len(test_images)/len(matched_images)*100:.1f}%)")
    
    # Create output structure
    for split in ['train', 'val', 'test']:
        (output_path / 'images' / split).mkdir(parents=True, exist_ok=True)
        (output_path / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    # Convert and copy
    splits = {
        'train': train_images,
        'val': val_images,
        'test': test_images
    }
    
    print(f"\n{'='*60}")
    print("CONVERTING TO YOLO FORMAT")
    print(f"{'='*60}")
    
    for split_name, split_images in splits.items():
        print(f"\nProcessing {split_name} split...")
        
        converted = 0
        
        for img_path in tqdm(split_images, desc=f"  {split_name}"):
            image_id = img_path.stem
            
            if image_id not in filtered_annotations:
                continue
            
            ann = filtered_annotations[image_id]
            
            # Create YOLO label file
            label_file = output_path / 'labels' / split_name / f"{image_id}.txt"
            with open(label_file, 'w') as f:
                for bbox in ann['bboxes']:
                    x_center, y_center, width, height = convert_bbox_to_yolo(bbox)
                    f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
            
            # Copy image
            target_img = output_path / 'images' / split_name / img_path.name
            shutil.copy2(img_path, target_img)
            
            converted += 1
        
        print(f"  Converted: {converted} images")
    
    # Create dataset.yaml
    yaml_content = f"""# YOLO Dataset Configuration
# Gesture dataset: {gesture_name}

path: {output_path.absolute()}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')
test: images/test  # test images (relative to 'path')

# Classes
nc: 1
names:
  0: {gesture_name}
"""
    
    yaml_path = output_path / "dataset.yaml"
    with open(yaml_path, 'w') as f:
        f.write(yaml_content)
    
    print(f"\n{'='*60}")
    print("CONVERSION COMPLETE!")
    print(f"{'='*60}")
    print(f"Output directory: {output_path.absolute()}")
    print(f"Dataset config: {yaml_path}")
    print(f"\nDataset ready for YOLO training!")


def main():
    parser = argparse.ArgumentParser(
        description="Prepare gesture dataset from HaGRID format"
    )
    parser.add_argument(
        "--gesture_dir",
        type=str,
        default="data/gesture_dataset",
        help="Directory containing gesture images"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/gesture_yolo",
        help="Output directory for YOLO format dataset"
    )
    parser.add_argument(
        "--gesture_name",
        type=str,
        default="like",
        help="Name of the gesture (e.g., 'like')"
    )
    parser.add_argument(
        "--class_id",
        type=int,
        default=0,
        help="Class ID to use (will be remapped when merging)"
    )
    parser.add_argument(
        "--no_download",
        action="store_true",
        help="Skip downloading annotations (use existing or fallback)"
    )
    
    args = parser.parse_args()
    
    prepare_gesture_dataset(
        gesture_images_dir=args.gesture_dir,
        output_dir=args.output,
        gesture_name=args.gesture_name,
        class_id=args.class_id,
        download_annotations=not args.no_download
    )


if __name__ == "__main__":
    main()

