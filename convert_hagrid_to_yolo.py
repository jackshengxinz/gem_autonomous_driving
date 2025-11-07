"""
Convert HaGRID dataset annotations to YOLO format.
Specifically for peace and peace_inverted gestures.
"""

import json
import shutil
from pathlib import Path
from tqdm import tqdm
import argparse
from typing import Dict, List, Tuple


class HaGRIDToYOLOConverter:
    """Convert HaGRID annotations to YOLO format."""
    
    def __init__(
        self,
        hagrid_dir: str,
        output_dir: str,
        target_gestures: List[str] = None
    ):
        """
        Initialize converter.
        
        Args:
            hagrid_dir: HaGRID dataset directory
            output_dir: Output directory for YOLO format dataset
            target_gestures: List of gestures to include
        """
        self.hagrid_dir = Path(hagrid_dir)
        self.output_dir = Path(output_dir)
        
        if target_gestures is None:
            self.target_gestures = ["peace", "peace_inverted"]
        else:
            self.target_gestures = target_gestures
        
        # Create class mapping
        self.class_to_idx = {
            gesture: idx for idx, gesture in enumerate(self.target_gestures)
        }
        
        print(f"Class mapping: {self.class_to_idx}")
    
    def convert_bbox_to_yolo(
        self,
        bbox: List[float],
        img_width: int = 1920,
        img_height: int = 1080
    ) -> Tuple[float, float, float, float]:
        """
        Convert HaGRID bbox [x, y, w, h] (normalized) to YOLO format.
        YOLO format: [x_center, y_center, width, height] (normalized)
        
        Args:
            bbox: [x_left, y_top, width, height] normalized to [0, 1]
            img_width: Image width (not used for normalized coords)
            img_height: Image height (not used for normalized coords)
        
        Returns:
            [x_center, y_center, width, height] in YOLO format
        """
        x_left, y_top, width, height = bbox
        
        # Calculate center coordinates
        x_center = x_left + width / 2
        y_center = y_top + height / 2
        
        return x_center, y_center, width, height
    
    def load_annotations(self, split: str) -> Dict:
        """Load annotations for a specific split."""
        # Try different possible annotation file locations
        possible_paths = [
            self.hagrid_dir / f"ann_{split}.json",
            self.hagrid_dir / "ann_train_val" / "ann_train_val.json",
            self.hagrid_dir / "ann_test" / "ann_test.json",
        ]
        
        for ann_path in possible_paths:
            if ann_path.exists():
                print(f"Loading annotations from: {ann_path}")
                with open(ann_path, 'r') as f:
                    return json.load(f)
        
        raise FileNotFoundError(
            f"Could not find annotations for {split} split. "
            f"Searched in: {[str(p) for p in possible_paths]}"
        )
    
    def filter_annotations(self, annotations: Dict) -> Dict:
        """Filter annotations to only include target gestures."""
        filtered = {}
        
        for image_id, ann in annotations.items():
            labels = ann.get('labels', [])
            bboxes = ann.get('bboxes', [])
            
            # Filter to target gestures only
            filtered_data = []
            for label, bbox in zip(labels, bboxes):
                if label in self.target_gestures:
                    filtered_data.append((label, bbox))
            
            if filtered_data:
                filtered[image_id] = {
                    'labels': [item[0] for item in filtered_data],
                    'bboxes': [item[1] for item in filtered_data],
                    'user_id': ann.get('user_id', '')
                }
        
        return filtered
    
    def convert_split(self, split: str):
        """Convert a specific dataset split to YOLO format."""
        print(f"\n{'='*60}")
        print(f"Converting {split} split")
        print(f"{'='*60}")
        
        # Load and filter annotations
        annotations = self.load_annotations(split)
        filtered_annotations = self.filter_annotations(annotations)
        
        print(f"Total annotations: {len(annotations)}")
        print(f"Filtered annotations: {len(filtered_annotations)}")
        
        # Create output directories
        images_dir = self.output_dir / "images" / split
        labels_dir = self.output_dir / "labels" / split
        images_dir.mkdir(parents=True, exist_ok=True)
        labels_dir.mkdir(parents=True, exist_ok=True)
        
        # Process each image
        copied_images = 0
        created_labels = 0
        
        for image_id, ann in tqdm(filtered_annotations.items(), desc=f"Processing {split}"):
            # Find source image
            source_image = None
            for possible_dir in [split, f"{split}_val", f"{split}_test"]:
                possible_path = self.hagrid_dir / possible_dir / f"{image_id}.jpg"
                if possible_path.exists():
                    source_image = possible_path
                    break
            
            if source_image is None or not source_image.exists():
                continue
            
            # Copy image
            target_image = images_dir / f"{image_id}.jpg"
            if not target_image.exists():
                shutil.copy2(source_image, target_image)
                copied_images += 1
            
            # Create YOLO format label file
            label_file = labels_dir / f"{image_id}.txt"
            with open(label_file, 'w') as f:
                for label, bbox in zip(ann['labels'], ann['bboxes']):
                    class_idx = self.class_to_idx[label]
                    x_center, y_center, width, height = self.convert_bbox_to_yolo(bbox)
                    f.write(f"{class_idx} {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
            
            created_labels += 1
        
        print(f"Copied images: {copied_images}")
        print(f"Created labels: {created_labels}")
    
    def create_yaml_config(self):
        """Create YOLO dataset configuration YAML file."""
        yaml_content = f"""# HaGRID Peace Gestures Dataset Configuration
# Generated for YOLO training

path: {self.output_dir.absolute()}  # dataset root dir
train: images/train  # train images (relative to 'path')
val: images/val  # val images (relative to 'path')
test: images/test  # test images (relative to 'path')

# Classes
names:
"""
        for gesture, idx in self.class_to_idx.items():
            yaml_content += f"  {idx}: {gesture}\n"
        
        yaml_path = self.output_dir / "dataset.yaml"
        with open(yaml_path, 'w') as f:
            f.write(yaml_content)
        
        print(f"\nCreated dataset config: {yaml_path}")
        return yaml_path
    
    def convert(self, splits: List[str] = None):
        """
        Convert all splits to YOLO format.
        
        Args:
            splits: List of splits to convert (default: ['train', 'val', 'test'])
        """
        if splits is None:
            splits = ['train', 'val', 'test']
        
        print(f"Converting HaGRID to YOLO format")
        print(f"Source: {self.hagrid_dir}")
        print(f"Output: {self.output_dir}")
        print(f"Target gestures: {self.target_gestures}")
        
        for split in splits:
            try:
                self.convert_split(split)
            except Exception as e:
                print(f"Error converting {split}: {e}")
                continue
        
        # Create YAML config
        yaml_path = self.create_yaml_config()
        
        print("\n" + "="*60)
        print("CONVERSION COMPLETE!")
        print("="*60)
        print(f"Dataset location: {self.output_dir.absolute()}")
        print(f"Config file: {yaml_path}")
        print("\nDataset structure:")
        print(f"  {self.output_dir}/")
        print(f"    ├── images/")
        print(f"    │   ├── train/")
        print(f"    │   ├── val/")
        print(f"    │   └── test/")
        print(f"    ├── labels/")
        print(f"    │   ├── train/")
        print(f"    │   ├── val/")
        print(f"    │   └── test/")
        print(f"    └── dataset.yaml")


def main():
    parser = argparse.ArgumentParser(
        description="Convert HaGRID dataset to YOLO format"
    )
    parser.add_argument(
        "--hagrid_dir",
        type=str,
        default="hagrid_peace",
        help="HaGRID dataset directory"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="yolo_peace_dataset",
        help="Output directory for YOLO format dataset"
    )
    parser.add_argument(
        "--gestures",
        type=str,
        nargs="+",
        default=["peace", "peace_inverted"],
        help="Target gestures to include"
    )
    parser.add_argument(
        "--splits",
        type=str,
        nargs="+",
        default=["train", "val", "test"],
        help="Dataset splits to convert"
    )
    
    args = parser.parse_args()
    
    converter = HaGRIDToYOLOConverter(
        hagrid_dir=args.hagrid_dir,
        output_dir=args.output_dir,
        target_gestures=args.gestures
    )
    
    converter.convert(splits=args.splits)


if __name__ == "__main__":
    main()

