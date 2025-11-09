"""
Validate and fix YOLO label files to prevent NaN losses.
Checks for invalid coordinates and fixes them.
"""

from pathlib import Path
import argparse
from tqdm import tqdm


def validate_label_file(label_path: Path) -> tuple[bool, list[str]]:
    """
    Validate a YOLO label file.
    
    Returns:
        (is_valid, fixed_lines)
    """
    fixed_lines = []
    is_valid = True
    
    try:
        with open(label_path, 'r') as f:
            lines = f.readlines()
        
        for line_num, line in enumerate(lines, 1):
            line = line.strip()
            if not line:
                continue
            
            parts = line.split()
            if len(parts) < 5:
                is_valid = False
                continue
            
            try:
                class_id = int(parts[0])
                x_center = float(parts[1])
                y_center = float(parts[2])
                width = float(parts[3])
                height = float(parts[4])
                
                # Check for NaN or Inf
                if any(not (0 <= val <= 1) for val in [x_center, y_center, width, height]):
                    # Fix out-of-bounds coordinates
                    x_center = max(0.0, min(1.0, x_center))
                    y_center = max(0.0, min(1.0, y_center))
                    width = max(0.0, min(1.0, width))
                    height = max(0.0, min(1.0, height))
                    
                    # Ensure box doesn't go outside image
                    if x_center + width/2 > 1.0:
                        width = 2 * (1.0 - x_center)
                    if x_center - width/2 < 0.0:
                        width = 2 * x_center
                    if y_center + height/2 > 1.0:
                        height = 2 * (1.0 - y_center)
                    if y_center - height/2 < 0.0:
                        height = 2 * y_center
                    
                    is_valid = False
                
                # Check for full-image boxes (might be problematic)
                if width >= 0.99 and height >= 0.99:
                    # Reduce size slightly to avoid edge cases
                    width = min(0.98, width)
                    height = min(0.98, height)
                    is_valid = False
                
                # Ensure minimum size
                if width < 0.01 or height < 0.01:
                    # Skip tiny boxes
                    continue
                
                fixed_lines.append(f"{class_id} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
                
            except (ValueError, IndexError) as e:
                is_valid = False
                continue
        
        return is_valid, fixed_lines
        
    except Exception as e:
        print(f"  Error reading {label_path}: {e}")
        return False, []


def validate_dataset(dataset_dir: Path, fix: bool = False):
    """Validate all label files in a dataset."""
    print(f"\n{'='*60}")
    print(f"Validating Dataset: {dataset_dir}")
    print(f"{'='*60}")
    
    splits = ['train', 'val', 'test']
    total_invalid = 0
    total_fixed = 0
    
    for split in splits:
        labels_dir = dataset_dir / 'labels' / split
        if not labels_dir.exists():
            # Try alternative structure
            labels_dir = dataset_dir / split / 'labels'
        
        if not labels_dir.exists():
            print(f"  {split}: Not found, skipping")
            continue
        
        label_files = list(labels_dir.glob("*.txt"))
        print(f"\n  {split.upper()}: {len(label_files)} label files")
        
        invalid_count = 0
        fixed_count = 0
        
        for label_file in tqdm(label_files, desc=f"    Validating {split}"):
            is_valid, fixed_lines = validate_label_file(label_file)
            
            if not is_valid:
                invalid_count += 1
                
                if fix and len(fixed_lines) > 0:
                    # Write fixed labels
                    with open(label_file, 'w') as f:
                        f.writelines(fixed_lines)
                    fixed_count += 1
                elif fix and len(fixed_lines) == 0:
                    # Empty file - delete it and corresponding image
                    label_file.unlink()
                    img_file = (dataset_dir / 'images' / split / f"{label_file.stem}.jpg")
                    if not img_file.exists():
                        img_file = (dataset_dir / 'images' / split / f"{label_file.stem}.png")
                    if img_file.exists():
                        img_file.unlink()
                    fixed_count += 1
        
        print(f"    Invalid labels: {invalid_count}")
        if fix:
            print(f"    Fixed labels: {fixed_count}")
        
        total_invalid += invalid_count
        total_fixed += fixed_count
    
    print(f"\n{'='*60}")
    print(f"Summary")
    print(f"{'='*60}")
    print(f"Total invalid labels: {total_invalid}")
    if fix:
        print(f"Total fixed: {total_fixed}")
        print(f"\nDataset has been fixed!")
    else:
        print(f"\nRun with --fix to automatically fix issues")


def main():
    parser = argparse.ArgumentParser(
        description="Validate and fix YOLO label files"
    )
    parser.add_argument(
        "--dataset",
        type=str,
        default="data/combined_dataset",
        help="Path to dataset directory"
    )
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Automatically fix invalid labels"
    )
    
    args = parser.parse_args()
    
    dataset_path = Path(args.dataset)
    if not dataset_path.exists():
        raise FileNotFoundError(f"Dataset not found: {dataset_path}")
    
    validate_dataset(dataset_path, fix=args.fix)


if __name__ == "__main__":
    main()

