"""
Identify gesture dataset format and check for annotations.
"""

from pathlib import Path
import json
import os

def check_for_annotations(gesture_dir: Path):
    """Check for annotation files in various locations."""
    print("="*60)
    print("CHECKING FOR ANNOTATION FILES")
    print("="*60)
    
    # Check in gesture_dataset directory
    print("\n1. Checking gesture_dataset directory:")
    json_files = list(gesture_dir.glob("*.json"))
    xml_files = list(gesture_dir.glob("*.xml"))
    txt_files = list(gesture_dir.glob("*.txt"))
    
    print(f"   JSON files: {len(json_files)}")
    if json_files:
        for f in json_files[:5]:
            print(f"     - {f.name}")
    
    print(f"   XML files: {len(xml_files)}")
    if xml_files:
        for f in xml_files[:5]:
            print(f"     - {f.name}")
    
    print(f"   TXT files: {len(txt_files)}")
    
    # Check in like subdirectory
    like_dir = gesture_dir / "like"
    if like_dir.exists():
        print("\n2. Checking like/ subdirectory:")
        like_json = list(like_dir.glob("*.json"))
        like_xml = list(like_dir.glob("*.xml"))
        like_txt = list(like_dir.glob("*.txt"))
        
        print(f"   JSON files: {len(like_json)}")
        print(f"   XML files: {len(like_xml)}")
        print(f"   TXT files: {len(like_txt)}")
    
    # Check parent directory
    parent_dir = gesture_dir.parent
    print("\n3. Checking parent data/ directory:")
    parent_json = list(parent_dir.glob("*.json"))
    print(f"   JSON files: {len(parent_json)}")
    if parent_json:
        for f in parent_json[:5]:
            print(f"     - {f.name}")
    
    # Check for HaGRID structure
    print("\n4. Checking for HaGRID structure:")
    possible_hagrid_paths = [
        gesture_dir / "ann_train_val.json",
        gesture_dir / "ann_test.json",
        gesture_dir / "ann_train.json",
        gesture_dir / "ann_val.json",
        parent_dir / "ann_train_val.json",
        parent_dir / "ann_test.json",
    ]
    
    found_hagrid = False
    for path in possible_hagrid_paths:
        if path.exists():
            print(f"   FOUND: {path}")
            found_hagrid = True
            # Try to read it
            try:
                with open(path, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        print(f"     Contains {len(data)} image annotations")
                        # Check first annotation structure
                        if len(data) > 0:
                            first_key = list(data.keys())[0]
                            first_ann = data[first_key]
                            print(f"     Sample keys: {list(first_ann.keys())}")
            except Exception as e:
                print(f"     Error reading: {e}")
    
    if not found_hagrid:
        print("   No HaGRID annotation files found")
    
    return json_files, xml_files, txt_files


def analyze_image_structure(gesture_dir: Path):
    """Analyze the image file structure."""
    print("\n" + "="*60)
    print("ANALYZING IMAGE STRUCTURE")
    print("="*60)
    
    like_dir = gesture_dir / "like"
    if not like_dir.exists():
        print("ERROR: like/ directory not found!")
        return
    
    images = list(like_dir.glob("*.jpg")) + list(like_dir.glob("*.png"))
    print(f"\nTotal images: {len(images)}")
    
    if len(images) > 0:
        sample = images[0]
        print(f"\nSample image: {sample.name}")
        print(f"Image path: {sample}")
        
        # Check image naming pattern
        print("\nFirst 10 image names:")
        for img in sorted(images)[:10]:
            print(f"  {img.name}")


def check_hagrid_format(gesture_dir: Path):
    """Check if this might be HaGRID format."""
    print("\n" + "="*60)
    print("CHECKING FOR HAGRID FORMAT")
    print("="*60)
    
    # HaGRID typically has:
    # - ann_train_val.json or ann_test.json
    # - Images in train/, val/, test/ subdirectories
    # - Image IDs match annotation keys
    
    like_dir = gesture_dir / "like"
    if like_dir.exists():
        images = list(like_dir.glob("*.jpg"))
        if len(images) > 0:
            sample_id = images[0].stem
            print(f"Sample image ID: {sample_id}")
            print(f"Image ID format: {type(sample_id)}")
            
            # Check if IDs look like HaGRID (UUID format)
            import re
            uuid_pattern = r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$'
            if re.match(uuid_pattern, sample_id):
                print("  Image IDs match HaGRID UUID format!")
                return True
            else:
                print("  Image IDs do not match HaGRID UUID format")
                return False
    
    return False


def main():
    gesture_dir = Path("data/gesture_dataset")
    
    if not gesture_dir.exists():
        print(f"ERROR: Gesture dataset not found at {gesture_dir}")
        return
    
    print("="*60)
    print("GESTURE DATASET IDENTIFICATION")
    print("="*60)
    print(f"Dataset location: {gesture_dir.absolute()}")
    
    # Check for annotations
    json_files, xml_files, txt_files = check_for_annotations(gesture_dir)
    
    # Analyze image structure
    analyze_image_structure(gesture_dir)
    
    # Check for HaGRID format
    is_hagrid = check_hagrid_format(gesture_dir)
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    if len(json_files) > 0:
        print("\nFOUND: JSON annotation files (possibly HaGRID or COCO format)")
        print("  Action: Check if these are HaGRID format and convert")
    elif is_hagrid:
        print("\nLIKELY: HaGRID format (based on image ID pattern)")
        print("  Action: Need to locate annotation JSON files")
    elif len(xml_files) > 0:
        print("\nFOUND: XML annotation files (Pascal VOC format)")
        print("  Action: Convert from Pascal VOC to YOLO")
    elif len(txt_files) > 0:
        print("\nFOUND: TXT files (possibly YOLO labels)")
        print("  Action: Verify YOLO format and structure")
    else:
        print("\nWARNING: No annotation files found!")
        print("  This dataset appears to be raw images only.")
        print("  Options:")
        print("    1. Locate annotation files elsewhere")
        print("    2. Use pre-annotation tool (LabelImg, CVAT, Roboflow)")
        print("    3. Create full-image bounding boxes (if images contain only gestures)")


if __name__ == "__main__":
    main()

