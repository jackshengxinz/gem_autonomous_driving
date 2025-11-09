"""
Save and backup the trained model from the best checkpoint.
"""

from pathlib import Path
import shutil
import pandas as pd
import argparse


def find_best_checkpoint(results_csv: Path, weights_dir: Path):
    """Find the best checkpoint based on validation metrics."""
    df = pd.read_csv(results_csv)
    
    # Filter out epochs with inf/nan
    valid_df = df[~df['train/box_loss'].astype(str).str.contains('inf|nan', case=False, na=False)]
    
    if len(valid_df) == 0:
        print("WARNING: No valid epochs found!")
        return None, None
    
    # Find best epoch by mAP50
    best_idx = valid_df['metrics/mAP50(B)'].idxmax()
    best_epoch = valid_df.loc[best_idx]
    
    epoch_num = int(best_epoch['epoch'])
    map50 = best_epoch['metrics/mAP50(B)']
    
    print(f"\nBest valid epoch: {epoch_num}")
    print(f"  mAP50: {map50:.4f}")
    print(f"  mAP50-95: {best_epoch['metrics/mAP50-95(B)']:.4f}")
    print(f"  Precision: {best_epoch['metrics/precision(B)']:.4f}")
    print(f"  Recall: {best_epoch['metrics/recall(B)']:.4f}")
    print(f"  Box Loss: {best_epoch['train/box_loss']:.4f}")
    
    # Find corresponding checkpoint
    checkpoint_files = [
        weights_dir / f"epoch{epoch_num}.pt",
        weights_dir / "best.pt",  # Fallback to best.pt
    ]
    
    for checkpoint in checkpoint_files:
        if checkpoint.exists():
            return checkpoint, epoch_num
    
    # If no epoch checkpoint, use best.pt
    if (weights_dir / "best.pt").exists():
        return weights_dir / "best.pt", epoch_num
    
    return None, None


def save_model(source_path: Path, output_dir: Path, model_name: str = "trained_model"):
    """Save model to a safe location."""
    output_dir.mkdir(parents=True, exist_ok=True)
    
    dest_path = output_dir / f"{model_name}.pt"
    
    print(f"\nCopying model...")
    print(f"  From: {source_path}")
    print(f"  To: {dest_path}")
    
    shutil.copy2(source_path, dest_path)
    
    file_size = dest_path.stat().st_size / (1024 * 1024)  # MB
    print(f"  Size: {file_size:.2f} MB")
    print(f"\nModel saved successfully!")
    
    return dest_path


def main():
    parser = argparse.ArgumentParser(
        description="Save trained model from best checkpoint"
    )
    parser.add_argument(
        "--training_dir",
        type=str,
        default="combined_detector_training/multi_class_detector",
        help="Training output directory"
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="saved_models",
        help="Directory to save the model"
    )
    parser.add_argument(
        "--model_name",
        type=str,
        default="multi_class_detector_best",
        help="Name for saved model"
    )
    
    args = parser.parse_args()
    
    training_dir = Path(args.training_dir)
    results_csv = training_dir / "results.csv"
    weights_dir = training_dir / "weights"
    
    if not results_csv.exists():
        print(f"ERROR: Results CSV not found: {results_csv}")
        return
    
    if not weights_dir.exists():
        print(f"ERROR: Weights directory not found: {weights_dir}")
        return
    
    print("="*60)
    print("SAVING TRAINED MODEL")
    print("="*60)
    
    # Find best checkpoint
    best_checkpoint, best_epoch = find_best_checkpoint(results_csv, weights_dir)
    
    if best_checkpoint is None:
        print("\nERROR: No valid checkpoint found!")
        print("Available checkpoints:")
        for ckpt in weights_dir.glob("*.pt"):
            print(f"  - {ckpt.name}")
        return
    
    # Save model
    output_dir = Path(args.output_dir)
    saved_path = save_model(best_checkpoint, output_dir, args.model_name)
    
    print(f"\n{'='*60}")
    print("MODEL SAVED SUCCESSFULLY!")
    print(f"{'='*60}")
    print(f"Saved model: {saved_path.absolute()}")
    print(f"Best epoch: {best_epoch}")
    print(f"\nYou can use this model for inference:")
    print(f"  from ultralytics import YOLO")
    print(f"  model = YOLO('{saved_path}')")
    print(f"  results = model('image.jpg')")


if __name__ == "__main__":
    main()

