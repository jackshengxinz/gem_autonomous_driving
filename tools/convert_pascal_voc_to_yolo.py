"""
Convert Pascal VOC (XML) annotations to YOLO format.
Specifically for stop sign dataset conversion.
"""

import xml.etree.ElementTree as ET
from pathlib import Path
import shutil
from typing import Tuple, List
import argparse
from sklearn.model_selection import train_test_split


def parse_xml_annotation(xml_path: Path) -> List[Tuple[int, float, float, float, float]]:
    """
    Parse Pascal VOC XML annotation file.
    
    Returns:
        List of (class_id, x_center, y_center, width, height) in normalized YOLO format
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()
    
    # Get image dimensions
    size = root.find('size')
    img_width = int(size.find('width').text)
    img_height = int(size.find('height').text)
    
    annotations = []
    
    # Parse all objects
    for obj in root.findall('object'):
        class_name = obj.find('name').text.lower()
        
        # Map class name to class ID
        # For stop signs, we'll use class_id 0 (will be remapped later)
        class_id = 0  # Default, can be customized
        
        bndbox = obj.find('bndbox')
        xmin = float(bndbox.find('xmin').text)
        ymin = float(bndbox.find('ymin').text)
        xmax = float(bndbox.find('xmax').text)
        ymax = float(bndbox.find('ymax').text)
        
        # Convert to YOLO format (normalized center coordinates)
        x_center = ((xmin + xmax) / 2.0) / img_width
        y_center = ((ymin + ymax) / 2.0) / img_height
        width = (xmax - xmin) / img_width
        height = (ymax - ymin) / img_height
        
        annotations.append((class_id, x_center, y_center, width, height))
    
    return annotations


def convert_dataset(
    source_dir: str,
    output_dir: str,
    class_name: str = "stop_sign",
    class_id: int = 0,
    train_ratio: float = 0.7,
    val_ratio: float = 0.2,
    test_ratio: float = 0.1
):
    """
    Convert Pascal VOC dataset to YOLO format.
    
    Args:
        source_dir: Directory with images/ and annotations/ folders
        output_dir: Output directory for YOLO format dataset
        class_name: Name of the class (for mapping)
        class_id: Class ID to use in YOLO format
        train_ratio: Ratio for training split
        val_ratio: Ratio for validation split
        test_ratio: Ratio for test split
    """
    source_path = Path(source_dir)
    output_path = Path(output_dir)
    
    images_dir = source_path / "images"
    annotations_dir = source_path / "annotations"
    
    if not images_dir.exists():
        raise FileNotFoundError(f"Images directory not found: {images_dir}")
    if not annotations_dir.exists():
        raise FileNotFoundError(f"Annotations directory not found: {annotations_dir}")
    
    # Get all image files
    image_files = sorted(list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg")))
    
    print(f"Found {len(image_files)} images")
    
    # Create output structure
    for split in ['train', 'val', 'test']:
        (output_path / 'images' / split).mkdir(parents=True, exist_ok=True)
        (output_path / 'labels' / split).mkdir(parents=True, exist_ok=True)
    
    # Split dataset
    train_files, temp_files = train_test_split(
        image_files, 
        test_size=(1 - train_ratio), 
        random_state=42
    )
    
    val_files, test_files = train_test_split(
        temp_files,
        test_size=(test_ratio / (val_ratio + test_ratio)),
        random_state=42
    )
    
    print(f"\nDataset splits:")
    print(f"  Train: {len(train_files)} ({len(train_files)/len(image_files)*100:.1f}%)")
    print(f"  Val: {len(val_files)} ({len(val_files)/len(image_files)*100:.1f}%)")
    print(f"  Test: {len(test_files)} ({len(test_files)/len(image_files)*100:.1f}%)")
    
    splits = {
        'train': train_files,
        'val': val_files,
        'test': test_files
    }
    
    # Convert each split
    for split_name, files in splits.items():
        print(f"\nConverting {split_name} split...")
        
        converted = 0
        skipped = 0
        
        for img_file in files:
            # Find corresponding XML annotation
            xml_file = annotations_dir / f"{img_file.stem}.xml"
            
            if not xml_file.exists():
                print(f"  WARNING: No annotation for {img_file.name}, skipping")
                skipped += 1
                continue
            
            # Parse XML and convert to YOLO format
            try:
                annotations = parse_xml_annotation(xml_file)
                
                if len(annotations) == 0:
                    print(f"  WARNING: No objects in {xml_file.name}, skipping")
                    skipped += 1
                    continue
                
                # Write YOLO label file
                label_file = output_path / 'labels' / split_name / f"{img_file.stem}.txt"
                with open(label_file, 'w') as f:
                    for class_id_ann, x_center, y_center, width, height in annotations:
                        # Use provided class_id
                        f.write(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
                
                # Copy image
                shutil.copy2(img_file, output_path / 'images' / split_name / img_file.name)
                
                converted += 1
                
            except Exception as e:
                print(f"  ERROR converting {img_file.name}: {e}")
                skipped += 1
                continue
        
        print(f"  Converted: {converted}, Skipped: {skipped}")
    
    # Create dataset.yaml
    yaml_content = f"""# YOLO Dataset Configuration
# Converted from Pascal VOC format

path: {output_path.absolute()}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')
test: images/test  # test images (relative to 'path')

# Classes
nc: 1
names:
  0: {class_name}
"""
    
    yaml_path = output_path / "dataset.yaml"
    with open(yaml_path, 'w') as f:
        f.write(yaml_content)
    
    print(f"\n{'='*60}")
    print("CONVERSION COMPLETE!")
    print(f"{'='*60}")
    print(f"Output directory: {output_path.absolute()}")
    print(f"Dataset config: {yaml_path}")
    print(f"\nDataset structure:")
    print(f"  {output_path}/")
    print(f"    - images/")
    print(f"      - train/ ({len(train_files)} images)")
    print(f"      - val/ ({len(val_files)} images)")
    print(f"      - test/ ({len(test_files)} images)")
    print(f"    - labels/")
    print(f"      - train/")
    print(f"      - val/")
    print(f"      - test/")
    print(f"    - dataset.yaml")


def main():
    parser = argparse.ArgumentParser(
        description="Convert Pascal VOC (XML) dataset to YOLO format"
    )
    parser.add_argument(
        "--source",
        type=str,
        default="data/stop_sign_dataset",
        help="Source directory with images/ and annotations/ folders"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/stop_sign_yolo",
        help="Output directory for YOLO format dataset"
    )
    parser.add_argument(
        "--class_name",
        type=str,
        default="stop_sign",
        help="Class name for YOLO format"
    )
    parser.add_argument(
        "--class_id",
        type=int,
        default=0,
        help="Class ID to use (will be remapped when merging)"
    )
    parser.add_argument(
        "--train_ratio",
        type=float,
        default=0.7,
        help="Training split ratio"
    )
    parser.add_argument(
        "--val_ratio",
        type=float,
        default=0.2,
        help="Validation split ratio"
    )
    parser.add_argument(
        "--test_ratio",
        type=float,
        default=0.1,
        help="Test split ratio"
    )
    
    args = parser.parse_args()
    
    # Validate ratios
    total = args.train_ratio + args.val_ratio + args.test_ratio
    if abs(total - 1.0) > 0.01:
        raise ValueError(f"Ratios must sum to 1.0, got {total}")
    
    convert_dataset(
        source_dir=args.source,
        output_dir=args.output,
        class_name=args.class_name,
        class_id=args.class_id,
        train_ratio=args.train_ratio,
        val_ratio=args.val_ratio,
        test_ratio=args.test_ratio
    )


if __name__ == "__main__":
    main()

