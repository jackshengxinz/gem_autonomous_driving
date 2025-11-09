"""
Verify YOLO dataset structure and statistics.
Checks images, labels, and class distribution.
"""

import argparse
from pathlib import Path
from typing import Dict, List
import yaml
from collections import Counter


def verify_yolo_dataset(dataset_dir: Path) -> Dict:
    """
    Verify YOLO dataset structure and contents.
    
    Args:
        dataset_dir: Path to dataset directory
        
    Returns:
        Dictionary with verification results
    """
    results = {
        'valid': True,
        'errors': [],
        'warnings': [],
        'statistics': {}
    }
    
    # Check for dataset.yaml
    yaml_path = dataset_dir / "dataset.yaml"
    if not yaml_path.exists():
        results['valid'] = False
        results['errors'].append(f"Missing dataset.yaml at {yaml_path}")
        return results
    
    # Load config
    with open(yaml_path, 'r') as f:
        config = yaml.safe_load(f)
    
    print(f"\n{'='*60}")
    print(f"Dataset: {dataset_dir}")
    print(f"{'='*60}")
    
    # Check required fields
    required_fields = ['path', 'train', 'val', 'names']
    for field in required_fields:
        if field not in config:
            results['errors'].append(f"Missing required field: {field}")
            results['valid'] = False
    
    if not results['valid']:
        return results
    
    # Get paths
    dataset_root = Path(config['path'])
    class_names = config['names']
    
    print(f"\nClasses ({len(class_names)}):")
    for idx, name in class_names.items():
        print(f"  {idx}: {name}")
    
    # Check each split
    for split in ['train', 'val', 'test']:
        if split not in config:
            if split == 'test':
                results['warnings'].append(f"No test split defined")
            continue
        
        print(f"\n{split.upper()} Split:")
        print("-" * 40)
        
        images_path = dataset_root / config[split]
        labels_path = dataset_root / "labels" / split
        
        # Check directories exist
        if not images_path.exists():
            results['errors'].append(f"{split} images not found: {images_path}")
            results['valid'] = False
            continue
        
        if not labels_path.exists():
            results['warnings'].append(f"{split} labels not found: {labels_path}")
            continue
        
        # Count files
        image_files = list(images_path.glob("*.jpg")) + list(images_path.glob("*.png"))
        label_files = list(labels_path.glob("*.txt"))
        
        num_images = len(image_files)
        num_labels = len(label_files)
        
        print(f"  Images: {num_images}")
        print(f"  Labels: {num_labels}")
        
        # Check for missing labels
        missing_labels = 0
        for img_file in image_files:
            label_file = labels_path / f"{img_file.stem}.txt"
            if not label_file.exists():
                missing_labels += 1
        
        if missing_labels > 0:
            results['warnings'].append(
                f"{split}: {missing_labels} images without labels"
            )
            print(f"  Missing labels: {missing_labels}")
        
        # Analyze class distribution
        class_counts = Counter()
        total_instances = 0
        
        for label_file in label_files:
            with open(label_file, 'r') as f:
                for line in f:
                    parts = line.strip().split()
                    if len(parts) >= 5:
                        class_id = int(parts[0])
                        class_counts[class_id] += 1
                        total_instances += 1
        
        print(f"  Total instances: {total_instances}")
        print(f"  Class distribution:")
        
        for class_id in sorted(class_counts.keys()):
            count = class_counts[class_id]
            percentage = (count / total_instances * 100) if total_instances > 0 else 0
            class_name = class_names.get(class_id, f"unknown_{class_id}")
            print(f"    {class_name}: {count} ({percentage:.1f}%)")
        
        # Check for class imbalance
        if class_counts:
            max_count = max(class_counts.values())
            min_count = min(class_counts.values())
            imbalance_ratio = max_count / min_count if min_count > 0 else float('inf')
            
            if imbalance_ratio > 5:
                results['warnings'].append(
                    f"{split}: Class imbalance detected (ratio: {imbalance_ratio:.1f}:1)"
                )
                print(f"  ⚠️  Class imbalance: {imbalance_ratio:.1f}:1")
        
        # Store statistics
        results['statistics'][split] = {
            'num_images': num_images,
            'num_labels': num_labels,
            'total_instances': total_instances,
            'class_counts': dict(class_counts)
        }
    
    return results


def main():
    parser = argparse.ArgumentParser(
        description="Verify YOLO dataset structure and statistics"
    )
    parser.add_argument(
        "--data_dir",
        type=str,
        required=True,
        help="Path to dataset directory"
    )
    
    args = parser.parse_args()
    
    dataset_dir = Path(args.data_dir)
    
    if not dataset_dir.exists():
        print(f"Error: Dataset directory not found: {dataset_dir}")
        return
    
    results = verify_yolo_dataset(dataset_dir)
    
    # Print summary
    print(f"\n{'='*60}")
    print("VERIFICATION SUMMARY")
    print(f"{'='*60}")
    
    if results['valid']:
        print("✅ Dataset structure is valid")
    else:
        print("❌ Dataset has errors:")
        for error in results['errors']:
            print(f"  - {error}")
    
    if results['warnings']:
        print(f"\n⚠️  Warnings ({len(results['warnings'])}):")
        for warning in results['warnings']:
            print(f"  - {warning}")
    
    if results['valid']:
        print("\n✅ Dataset is ready for training!")
    else:
        print("\n❌ Please fix errors before training")


if __name__ == "__main__":
    main()

