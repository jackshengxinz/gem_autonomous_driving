"""
Download only peace and peace_inverted gestures from HaGRID dataset.
This script uses HaGRID's download mechanism to fetch only the required images.
"""

import os
import json
import shutil
import subprocess
from pathlib import Path
import argparse


def clone_hagrid_repo(temp_dir: Path):
    """Clone HaGRID repository for download scripts."""
    print("Cloning HaGRID repository...")
    repo_url = "https://github.com/hukenovs/hagrid.git"
    
    if temp_dir.exists():
        print(f"HaGRID repo already exists at {temp_dir}")
        return
    
    subprocess.run(["git", "clone", repo_url, str(temp_dir)], check=True)
    print("HaGRID repository cloned successfully")


def download_specific_gestures(
    output_dir: str = "hagrid_peace",
    gestures: list = None,
    dataset_type: str = "subsample"  # 'subsample' or 'full'
):
    """
    Download specific gestures from HaGRID dataset.
    
    Args:
        output_dir: Output directory for the dataset
        gestures: List of gestures to download (default: ['peace', 'peace_inverted'])
        dataset_type: 'subsample' (170k images) or 'full' (550k images)
    """
    if gestures is None:
        gestures = ["peace", "peace_inverted"]
    
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    
    # Create temporary directory for HaGRID repo
    temp_dir = output_path / "hagrid_repo"
    
    try:
        # Clone HaGRID repository
        clone_hagrid_repo(temp_dir)
        
        # Change to HaGRID directory
        original_dir = os.getcwd()
        os.chdir(temp_dir)
        
        # Install required packages
        print("\nInstalling required packages...")
        subprocess.run(["pip", "install", "-r", "requirements.txt"], check=True)
        
        # Download annotations and images for specific gestures
        print(f"\nDownloading {dataset_type} dataset for gestures: {gestures}")
        
        cmd = [
            "python", "download.py",
            "--targets", *gestures,
            "--save_path", str(output_path.absolute()),
        ]
        
        if dataset_type == "subsample":
            cmd.append("--subsample")
        
        print(f"Running: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
        
        os.chdir(original_dir)
        
        print(f"\nDataset downloaded successfully to: {output_path.absolute()}")
        print(f"Gestures: {', '.join(gestures)}")
        
        # Print statistics
        print_dataset_statistics(output_path)
        
    except Exception as e:
        print(f"Error during download: {e}")
        os.chdir(original_dir)
        raise
    finally:
        # Optionally clean up repository
        if temp_dir.exists():
            print(f"\nNote: HaGRID repository kept at {temp_dir}")
            print("You can delete it manually if not needed.")


def print_dataset_statistics(dataset_path: Path):
    """Print statistics about the downloaded dataset."""
    print("\n" + "="*60)
    print("DATASET STATISTICS")
    print("="*60)
    
    for split in ["train", "val", "test"]:
        split_dir = dataset_path / split
        if split_dir.exists():
            num_images = len(list(split_dir.glob("*.jpg")))
            print(f"{split.capitalize()} images: {num_images}")
    
    # Check for annotations
    ann_train = dataset_path / "ann_train_val" / "ann_train_val.json"
    ann_test = dataset_path / "ann_test" / "ann_test.json"
    
    if ann_train.exists():
        print(f"\nTrain/Val annotations found")
    if ann_test.exists():
        print(f"Test annotations found")


def main():
    parser = argparse.ArgumentParser(
        description="Download peace and peace_inverted gestures from HaGRID"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="hagrid_peace",
        help="Output directory for dataset (default: hagrid_peace)"
    )
    parser.add_argument(
        "--gestures",
        type=str,
        nargs="+",
        default=["peace", "peace_inverted"],
        help="Gestures to download (default: peace peace_inverted)"
    )
    parser.add_argument(
        "--dataset_type",
        type=str,
        choices=["subsample", "full"],
        default="subsample",
        help="Dataset type: subsample (170k) or full (550k) images"
    )
    
    args = parser.parse_args()
    
    download_specific_gestures(
        output_dir=args.output_dir,
        gestures=args.gestures,
        dataset_type=args.dataset_type
    )
    
    print("\n" + "="*60)
    print("DOWNLOAD COMPLETE!")
    print("="*60)
    print(f"Dataset location: {Path(args.output_dir).absolute()}")
    print("\nNext step: Convert to YOLO format")
    print("Run: python convert_hagrid_to_yolo.py")


if __name__ == "__main__":
    main()

