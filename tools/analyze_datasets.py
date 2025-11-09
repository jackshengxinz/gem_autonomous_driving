"""
Analyze all datasets in the data folder to check structure and usability for YOLO training.
"""

from pathlib import Path
import xml.etree.ElementTree as ET
import os

def analyze_gesture_dataset():
    """Analyze gesture dataset structure."""
    print("\n" + "="*60)
    print("GESTURE DATASET ANALYSIS")
    print("="*60)
    
    gesture_dir = Path("data/gesture_dataset")
    if not gesture_dir.exists():
        print("ERROR: Gesture dataset not found!")
        return None
    
    # Check structure
    subdirs = [d for d in gesture_dir.iterdir() if d.is_dir()]
    print(f"Found subdirectories: {[d.name for d in gesture_dir.iterdir() if d.is_dir()]}")
    
    like_dir = gesture_dir / "like"
    if like_dir.exists():
        images = list(like_dir.glob("*.jpg"))
        print(f"  Images in 'like' folder: {len(images)}")
        
        # Check for labels
        labels = list(like_dir.glob("*.txt"))
        print(f"  Label files (.txt): {len(labels)}")
        
        # Check for YAML config
        yaml_files = list(gesture_dir.glob("*.yaml")) + list(gesture_dir.glob("*.yml"))
        print(f"  YAML config files: {len(yaml_files)}")
        
        if len(labels) == 0:
            print("  WARNING: No YOLO label files found!")
            print("     This dataset needs conversion to YOLO format.")
        
        return {
            "path": str(gesture_dir),
            "format": "unknown",
            "images": len(images),
            "labels": len(labels),
            "ready": len(labels) > 0
        }
    
    return None


def analyze_stop_sign_dataset():
    """Analyze stop sign dataset structure."""
    print("\n" + "="*60)
    print("STOP SIGN DATASET ANALYSIS")
    print("="*60)
    
    stop_dir = Path("data/stop_sign_dataset")
    if not stop_dir.exists():
        print("ERROR: Stop sign dataset not found!")
        return None
    
    images_dir = stop_dir / "images"
    annotations_dir = stop_dir / "annotations"
    
    images = list(images_dir.glob("*.png")) + list(images_dir.glob("*.jpg"))
    xml_files = list(annotations_dir.glob("*.xml"))
    
    print(f"  Images: {len(images)}")
    print(f"  XML annotations: {len(xml_files)}")
    
    # Check if they match
    if len(images) != len(xml_files):
        print(f"  WARNING: Image count ({len(images)}) != annotation count ({len(xml_files)})")
    
    # Check a sample XML
    if len(xml_files) > 0:
        sample_xml = xml_files[0]
        try:
            tree = ET.parse(sample_xml)
            root = tree.getroot()
            objects = root.findall('object')
            print(f"  Sample annotation ({sample_xml.name}): {len(objects)} objects")
            if len(objects) > 0:
                obj_name = objects[0].find('name').text
                print(f"    Class name: {obj_name}")
        except Exception as e:
            print(f"  ERROR: Error reading XML: {e}")
    
    print("  Format: Pascal VOC (XML)")
    print("  WARNING: Needs conversion to YOLO format!")
    
    return {
        "path": str(stop_dir),
        "format": "pascal_voc",
        "images": len(images),
        "annotations": len(xml_files),
        "ready": False
    }


def analyze_traffic_cone_dataset():
    """Analyze traffic cone dataset structure."""
    print("\n" + "="*60)
    print("TRAFFIC CONE DATASET ANALYSIS")
    print("="*60)
    
    cone_dir = Path("data/traffic_cone_dataset")
    if not cone_dir.exists():
        print("ERROR: Traffic cone dataset not found!")
        return None
    
    # Check YAML config
    yaml_file = cone_dir / "data.yaml"
    if yaml_file.exists():
        print(f"  OK: Found data.yaml")
        with open(yaml_file, 'r') as f:
            content = f.read()
            print(f"  Content:\n{content}")
    
    # Check train/val/test splits
    splits = {}
    for split in ["train", "valid", "test"]:
        images_dir = cone_dir / split / "images"
        labels_dir = cone_dir / split / "labels"
        
        if images_dir.exists():
            images = list(images_dir.glob("*.jpg")) + list(images_dir.glob("*.png"))
            labels = list(labels_dir.glob("*.txt"))
            splits[split] = {"images": len(images), "labels": len(labels)}
            print(f"  {split.capitalize()}: {len(images)} images, {len(labels)} labels")
            
            if len(images) != len(labels):
                print(f"    WARNING: Image/Label mismatch!")
    
    # Check a sample label
    train_labels = list((cone_dir / "train" / "labels").glob("*.txt"))
    if len(train_labels) > 0:
        sample_label = train_labels[0]
        with open(sample_label, 'r') as f:
            lines = f.readlines()
            print(f"  Sample label ({sample_label.name}): {len(lines)} objects")
            if len(lines) > 0:
                print(f"    First line: {lines[0].strip()}")
    
    print("  Format: YOLO (ready to use!)")
    print("  OK: READY FOR TRAINING")
    
    return {
        "path": str(cone_dir),
        "format": "yolo",
        "splits": splits,
        "ready": True
    }


def main():
    print("\n" + "="*60)
    print("DATASET ANALYSIS FOR YOLO TRAINING")
    print("="*60)
    
    results = {}
    
    # Analyze each dataset
    results["gesture"] = analyze_gesture_dataset()
    results["stop_sign"] = analyze_stop_sign_dataset()
    results["traffic_cone"] = analyze_traffic_cone_dataset()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    ready_count = sum(1 for r in results.values() if r and r.get("ready", False))
    total_count = sum(1 for r in results.values() if r is not None)
    
    print(f"\nDatasets found: {total_count}")
    print(f"Ready for training: {ready_count}")
    print(f"Need conversion: {total_count - ready_count}")
    
    print("\nRecommendations:")
    if results["gesture"] and not results["gesture"].get("ready"):
        print("  1. Convert gesture dataset to YOLO format")
    if results["stop_sign"] and not results["stop_sign"].get("ready"):
        print("  2. Convert stop sign dataset from Pascal VOC to YOLO format")
    if results["traffic_cone"] and results["traffic_cone"].get("ready"):
        print("  3. OK: Traffic cone dataset is ready!")
    
    if ready_count < 3:
        print("  4. Merge all datasets into a combined YOLO format")
        print("  5. Create a combined dataset.yaml file")


if __name__ == "__main__":
    main()

