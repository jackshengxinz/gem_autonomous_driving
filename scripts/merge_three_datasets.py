"""
Merge three YOLO datasets: gesture, stop_sign, and traffic_cone.
Creates a unified dataset for 3-class detection.
"""

import shutil
from pathlib import Path
from tqdm import tqdm
from typing import List, Union
import argparse
import yaml
from sklearn.utils import shuffle


class ThreeClassDatasetMerger:
    """Merge gesture, stop_sign, and traffic_cone datasets."""
    
    def __init__(self, output_dir: str = "data/combined_dataset", data_root: Union[str, Path, None] = None):
        """Initialize merger with 3-class mapping."""
        self.script_dir = Path(__file__).resolve().parent
        self.project_root = self.script_dir.parent
        self.output_dir = self._resolve_repo_path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.data_root = self._resolve_repo_path(data_root) if data_root else self.project_root / "data"
        
        print(f"Project root: {self.project_root}")
        print(f"Data root: {self.data_root}")
        print(f"Output dir: {self.output_dir}")
        
        # Class mapping for 3 classes
        self.class_mapping = {
            'gesture': 0,      # like gesture
            'stop_sign': 1,
            'traffic_cone': 2
        }
        
        print(f"Class mapping ({len(self.class_mapping)} classes):")
        for name, idx in self.class_mapping.items():
            print(f"  {idx}: {name}")
    
    def _resolve_repo_path(self, path_value: Union[str, Path]):
        path = Path(path_value)
        if path.is_absolute():
            return path
        return (self.project_root / path).resolve()
    
    def merge_dataset(
        self,
        dataset_path: Path,
        dataset_name: str,
        source_class_id: int,
        target_class_id: int,
        splits: List[str] = None
    ):
        """
        Merge a single dataset into combined dataset.
        
        Args:
            dataset_path: Path to source dataset
            dataset_name: Prefix for images
            source_class_id: Original class ID in source dataset
            target_class_id: Target class ID in combined dataset
            splits: Dataset splits to merge
        """
        if splits is None:
            splits = ['train', 'val', 'test']
        
        print(f"\n{'='*60}")
        print(f"Merging: {dataset_name}")
        print(f"  Source class ID: {source_class_id} -> Target class ID: {target_class_id}")
        print(f"{'='*60}")
        
        for split in splits:
            # Handle different split names (valid vs val)
            source_images_dir = None
            source_labels_dir = None
            
            # Try different possible paths
            possible_paths = [
                (dataset_path / "images" / split, dataset_path / "labels" / split),
                (dataset_path / split / "images", dataset_path / split / "labels"),
                (dataset_path / split / "images", dataset_path / split / "labels"),
            ]
            
            # Special case for traffic_cone (uses "valid" instead of "val")
            if split == "val" and (dataset_path / "valid" / "images").exists():
                possible_paths.insert(0, (
                    dataset_path / "valid" / "images",
                    dataset_path / "valid" / "labels"
                ))
            
            for img_dir, lbl_dir in possible_paths:
                if img_dir.exists() and lbl_dir.exists():
                    source_images_dir = img_dir
                    source_labels_dir = lbl_dir
                    break
            
            if not source_images_dir or not source_images_dir.exists():
                print(f"  Skipping {split} (not found)")
                continue
            
            # Target paths
            target_images_dir = self.output_dir / "images" / split
            target_labels_dir = self.output_dir / "labels" / split
            target_images_dir.mkdir(parents=True, exist_ok=True)
            target_labels_dir.mkdir(parents=True, exist_ok=True)
            
            # Get all images
            image_files = sorted(list(source_images_dir.glob("*.jpg")) + 
                                 list(source_images_dir.glob("*.png")))
            
            copied = 0
            
            for img_file in tqdm(image_files, desc=f"  {split}"):
                # Create unique filename
                new_img_name = f"{dataset_name}_{img_file.name}"
                target_img_path = target_images_dir / new_img_name
                
                # Corresponding label file
                label_file = source_labels_dir / f"{img_file.stem}.txt"
                
                if not label_file.exists():
                    continue
                
                # Copy image
                shutil.copy2(img_file, target_img_path)
                
                # Remap class ID in label
                target_label_path = target_labels_dir / f"{Path(new_img_name).stem}.txt"
                
                with open(label_file, 'r') as f_in, open(target_label_path, 'w') as f_out:
                    for line in f_in:
                        parts = line.strip().split()
                        if len(parts) >= 5:
                            # Replace class ID
                            parts[0] = str(target_class_id)
                            f_out.write(' '.join(parts) + '\n')
                
                copied += 1
            
            print(f"    Copied: {copied} images")
    
    def create_yaml_config(self):
        """Create combined dataset YAML configuration."""
        yaml_content = f"""# Combined Multi-Class Dataset Configuration
# Classes: gesture, stop_sign, traffic_cone

path: {self.output_dir.absolute()}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')
test: images/test  # test images (relative to 'path')

# Classes
nc: {len(self.class_mapping)}
names:
"""
        for name, idx in sorted(self.class_mapping.items(), key=lambda x: x[1]):
            yaml_content += f"  {idx}: {name}\n"
        
        yaml_path = self.output_dir / "dataset.yaml"
        with open(yaml_path, 'w') as f:
            f.write(yaml_content)
        
        print(f"\nCreated dataset config: {yaml_path}")
        return yaml_path
    
    def merge_all(self):
        """Merge all three datasets."""
        print("="*60)
        print("MERGING THREE DATASETS")
        print("="*60)
        
        # Merge gesture dataset
        gesture_path = self.data_root / "gesture_dataset"
        if gesture_path.exists():
            self.merge_dataset(
                dataset_path=gesture_path,
                dataset_name="gesture",
                source_class_id=0,  # like gesture is class 0 in source
                target_class_id=0   # gesture is class 0 in combined
            )
        else:
            print("WARNING: gesture_dataset not found!")
        
        # Merge stop sign dataset
        stop_sign_path = self.data_root / "stop_sign_yolo"
        if stop_sign_path.exists():
            self.merge_dataset(
                dataset_path=stop_sign_path,
                dataset_name="stop_sign",
                source_class_id=0,  # stop_sign is class 0 in source
                target_class_id=1   # stop_sign is class 1 in combined
            )
        else:
            print("WARNING: stop_sign_yolo not found!")
        
        # Merge traffic cone dataset
        traffic_cone_path = self.data_root / "traffic_cone_dataset"
        if traffic_cone_path.exists():
            self.merge_dataset(
                dataset_path=traffic_cone_path,
                dataset_name="traffic_cone",
                source_class_id=0,  # Safety Cone is class 0 in source
                target_class_id=2   # traffic_cone is class 2 in combined
            )
        else:
            print("WARNING: traffic_cone_dataset not found!")
        
        # Create YAML config
        yaml_path = self.create_yaml_config()
        
        # Print summary
        print(f"\n{'='*60}")
        print("MERGE COMPLETE!")
        print(f"{'='*60}")
        print(f"Combined dataset: {self.output_dir.absolute()}")
        print(f"Config file: {yaml_path}")
        
        # Count images
        for split in ['train', 'val', 'test']:
            images_dir = self.output_dir / "images" / split
            if images_dir.exists():
                count = len(list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png")))
                print(f"  {split}: {count} images")


def main():
    parser = argparse.ArgumentParser(
        description="Merge gesture, stop_sign, and traffic_cone datasets"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="data/combined_dataset",
        help="Output directory for combined dataset"
    )
    parser.add_argument(
        "--data-root",
        type=str,
        default=None,
        help="Root directory containing gesture, stop_sign, and traffic_cone datasets"
    )
    
    args = parser.parse_args()
    
    merger = ThreeClassDatasetMerger(output_dir=args.output, data_root=args.data_root)
    merger.merge_all()


if __name__ == "__main__":
    main()

