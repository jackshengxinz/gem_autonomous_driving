"""
Merge multiple YOLO datasets into a unified multi-class detection dataset.
Combines HaGRID peace gestures, stop signs, and traffic cones.
"""

import json
import shutil
from pathlib import Path
from tqdm import tqdm
from typing import Dict, List, Tuple
import argparse
import yaml


class YOLODatasetMerger:
    """Merge multiple YOLO format datasets into one unified dataset."""
    
    def __init__(
        self,
        output_dir: str = "combined_dataset",
        class_mapping: Dict[str, int] = None
    ):
        """
        Initialize dataset merger.
        
        Args:
            output_dir: Output directory for merged dataset
            class_mapping: Custom class name to ID mapping
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Default class mapping
        if class_mapping is None:
            self.class_mapping = {
                'peace': 0,
                'peace_inverted': 1,
                'stop_sign': 2,
                'traffic_cone': 3
            }
        else:
            self.class_mapping = class_mapping
        
        self.num_classes = len(self.class_mapping)
        
        print(f"Class mapping ({self.num_classes} classes):")
        for name, idx in self.class_mapping.items():
            print(f"  {idx}: {name}")
    
    def load_dataset_yaml(self, yaml_path: Path) -> Dict:
        """Load YOLO dataset YAML configuration."""
        with open(yaml_path, 'r') as f:
            return yaml.safe_load(f)
    
    def remap_class_ids(
        self,
        label_file: Path,
        source_class_map: Dict[str, int],
        target_class_map: Dict[str, int]
    ) -> List[str]:
        """
        Remap class IDs from source dataset to target unified mapping.
        
        Args:
            label_file: Path to YOLO label file
            source_class_map: Source dataset class mapping {name: id}
            target_class_map: Target unified class mapping {name: id}
            
        Returns:
            List of remapped label lines
        """
        # Create reverse mapping for source
        source_id_to_name = {v: k for k, v in source_class_map.items()}
        
        remapped_lines = []
        
        with open(label_file, 'r') as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) < 5:
                    continue
                
                source_class_id = int(parts[0])
                
                # Get class name from source ID
                if source_class_id in source_id_to_name:
                    class_name = source_id_to_name[source_class_id]
                    
                    # Map to target ID
                    if class_name in target_class_map:
                        target_class_id = target_class_map[class_name]
                        parts[0] = str(target_class_id)
                        remapped_lines.append(' '.join(parts))
        
        return remapped_lines
    
    def merge_dataset(
        self,
        dataset_path: Path,
        dataset_name: str,
        source_class_map: Dict[str, int],
        splits: List[str] = None
    ):
        """
        Merge a single dataset into the combined dataset.
        
        Args:
            dataset_path: Path to source dataset
            dataset_name: Name prefix for images (for tracking source)
            source_class_map: Source dataset class mapping
            splits: Dataset splits to merge (default: ['train', 'val', 'test'])
        """
        if splits is None:
            splits = ['train', 'val', 'test']
        
        print(f"\n{'='*60}")
        print(f"Merging dataset: {dataset_name}")
        print(f"{'='*60}")
        print(f"Source: {dataset_path}")
        
        for split in splits:
            print(f"\nProcessing {split} split...")
            
            # Source paths
            source_images_dir = dataset_path / "images" / split
            source_labels_dir = dataset_path / "labels" / split
            
            if not source_images_dir.exists():
                print(f"  Skipping {split} (not found)")
                continue
            
            # Target paths
            target_images_dir = self.output_dir / "images" / split
            target_labels_dir = self.output_dir / "labels" / split
            target_images_dir.mkdir(parents=True, exist_ok=True)
            target_labels_dir.mkdir(parents=True, exist_ok=True)
            
            # Get all images
            image_files = list(source_images_dir.glob("*.jpg")) + \
                         list(source_images_dir.glob("*.png"))
            
            copied_count = 0
            skipped_count = 0
            
            for img_file in tqdm(image_files, desc=f"  {split}"):
                # Create unique filename with dataset prefix
                new_img_name = f"{dataset_name}_{img_file.name}"
                target_img_path = target_images_dir / new_img_name
                
                # Corresponding label file
                label_file = source_labels_dir / f"{img_file.stem}.txt"
                new_label_name = f"{dataset_name}_{img_file.stem}.txt"
                target_label_path = target_labels_dir / new_label_name
                
                # Skip if label doesn't exist
                if not label_file.exists():
                    skipped_count += 1
                    continue
                
                # Copy image
                if not target_img_path.exists():
                    shutil.copy2(img_file, target_img_path)
                
                # Remap and copy label
                remapped_labels = self.remap_class_ids(
                    label_file,
                    source_class_map,
                    self.class_mapping
                )
                
                if remapped_labels:
                    with open(target_label_path, 'w') as f:
                        f.write('\n'.join(remapped_labels) + '\n')
                    copied_count += 1
                else:
                    skipped_count += 1
            
            print(f"  Copied: {copied_count}, Skipped: {skipped_count}")
    
    def create_merged_yaml(self):
        """Create YAML configuration for merged dataset."""
        yaml_content = {
            'path': str(self.output_dir.absolute()),
            'train': 'images/train',
            'val': 'images/val',
            'test': 'images/test',
            'names': self.class_mapping
        }
        
        yaml_path = self.output_dir / "dataset.yaml"
        with open(yaml_path, 'w') as f:
            yaml.dump(yaml_content, f, default_flow_style=False, sort_keys=False)
        
        print(f"\nCreated merged dataset config: {yaml_path}")
        return yaml_path
    
    def print_statistics(self):
        """Print statistics about the merged dataset."""
        print("\n" + "="*60)
        print("MERGED DATASET STATISTICS")
        print("="*60)
        
        for split in ['train', 'val', 'test']:
            images_dir = self.output_dir / "images" / split
            labels_dir = self.output_dir / "labels" / split
            
            if images_dir.exists():
                num_images = len(list(images_dir.glob("*.jpg"))) + \
                            len(list(images_dir.glob("*.png")))
                num_labels = len(list(labels_dir.glob("*.txt"))) if labels_dir.exists() else 0
                
                print(f"\n{split.capitalize()}:")
                print(f"  Images: {num_images}")
                print(f"  Labels: {num_labels}")
                
                # Count instances per class
                if labels_dir.exists():
                    class_counts = {name: 0 for name in self.class_mapping.keys()}
                    
                    for label_file in labels_dir.glob("*.txt"):
                        with open(label_file, 'r') as f:
                            for line in f:
                                parts = line.strip().split()
                                if len(parts) >= 5:
                                    class_id = int(parts[0])
                                    # Find class name
                                    for name, cid in self.class_mapping.items():
                                        if cid == class_id:
                                            class_counts[name] += 1
                                            break
                    
                    print(f"  Class distribution:")
                    for name, count in class_counts.items():
                        print(f"    {name}: {count}")


def main():
    parser = argparse.ArgumentParser(
        description="Merge multiple YOLO datasets into unified dataset"
    )
    
    # Dataset paths
    parser.add_argument(
        "--hagrid",
        type=str,
        default="yolo_peace_dataset",
        help="Path to HaGRID peace gestures dataset"
    )
    parser.add_argument(
        "--stop_signs",
        type=str,
        help="Path to stop signs dataset (YOLO format)"
    )
    parser.add_argument(
        "--traffic_cones",
        type=str,
        help="Path to traffic cones dataset (YOLO format)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="combined_dataset",
        help="Output directory for merged dataset"
    )
    
    # Class mapping
    parser.add_argument(
        "--class_names",
        type=str,
        nargs="+",
        default=["peace", "peace_inverted", "stop_sign", "traffic_cone"],
        help="List of class names in order"
    )
    
    args = parser.parse_args()
    
    # Create class mapping
    class_mapping = {name: idx for idx, name in enumerate(args.class_names)}
    
    # Initialize merger
    merger = YOLODatasetMerger(
        output_dir=args.output,
        class_mapping=class_mapping
    )
    
    print("="*60)
    print("YOLO Dataset Merger")
    print("="*60)
    print(f"Output: {merger.output_dir.absolute()}")
    
    # Merge HaGRID dataset
    hagrid_path = Path(args.hagrid)
    if hagrid_path.exists():
        hagrid_class_map = {
            'peace': 0,
            'peace_inverted': 1
        }
        merger.merge_dataset(
            dataset_path=hagrid_path,
            dataset_name="hagrid",
            source_class_map=hagrid_class_map
        )
    else:
        print(f"\nWarning: HaGRID dataset not found at {hagrid_path}")
    
    # Merge stop signs dataset
    if args.stop_signs:
        stop_signs_path = Path(args.stop_signs)
        if stop_signs_path.exists():
            # Assume single-class dataset
            stop_class_map = {'stop_sign': 0}
            merger.merge_dataset(
                dataset_path=stop_signs_path,
                dataset_name="stopsign",
                source_class_map=stop_class_map
            )
        else:
            print(f"\nWarning: Stop signs dataset not found at {stop_signs_path}")
    
    # Merge traffic cones dataset
    if args.traffic_cones:
        cones_path = Path(args.traffic_cones)
        if cones_path.exists():
            # Assume single-class dataset
            cone_class_map = {'traffic_cone': 0}
            merger.merge_dataset(
                dataset_path=cones_path,
                dataset_name="cone",
                source_class_map=cone_class_map
            )
        else:
            print(f"\nWarning: Traffic cones dataset not found at {cones_path}")
    
    # Create merged YAML
    yaml_path = merger.create_merged_yaml()
    
    # Print statistics
    merger.print_statistics()
    
    print("\n" + "="*60)
    print("MERGE COMPLETE!")
    print("="*60)
    print(f"Dataset location: {merger.output_dir.absolute()}")
    print(f"Config file: {yaml_path}")
    print("\nNext step: Train combined detector")
    print(f"python train_combined_detector.py --dataset {yaml_path}")


if __name__ == "__main__":
    main()

