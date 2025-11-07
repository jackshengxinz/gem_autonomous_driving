"""
Fine-tune YOLO model on peace and peace_inverted gestures.
Uses JAX-style functional programming patterns and best practices.
"""

from pathlib import Path
from typing import Optional, Dict, Any
import argparse

from ultralytics import YOLO


def validate_dataset(dataset_yaml: Path) -> bool:
    """
    Validate that dataset configuration exists and is properly formatted.
    
    Args:
        dataset_yaml: Path to dataset YAML file
        
    Returns:
        True if valid, raises exception otherwise
    """
    if not dataset_yaml.exists():
        raise FileNotFoundError(f"Dataset config not found: {dataset_yaml}")
    
    # Check if required directories exist
    import yaml
    with open(dataset_yaml, 'r') as f:
        config = yaml.safe_load(f)
    
    dataset_root = Path(config['path'])
    train_path = dataset_root / config['train']
    val_path = dataset_root / config['val']
    
    if not train_path.exists():
        raise FileNotFoundError(f"Training images not found: {train_path}")
    
    if not val_path.exists():
        raise FileNotFoundError(f"Validation images not found: {val_path}")
    
    print(f"Dataset validated successfully")
    print(f"  Train: {train_path}")
    print(f"  Val: {val_path}")
    print(f"  Classes: {config['names']}")
    
    return True


def train_yolo_model(
    dataset_yaml: str,
    model_name: str = "yolo11n.pt",
    epochs: int = 100,
    imgsz: int = 640,
    batch: int = 16,
    device: str = "0",
    project: str = "yolo_peace_training",
    name: str = "peace_gesture_detector",
    **kwargs
) -> Dict[str, Any]:
    """
    Fine-tune YOLO model on peace gestures dataset.
    
    Args:
        dataset_yaml: Path to dataset YAML configuration
        model_name: YOLO model to use (yolo11n.pt, yolo11s.pt, etc.)
        epochs: Number of training epochs
        imgsz: Input image size
        batch: Batch size
        device: Device to use ('0' for GPU, 'cpu' for CPU)
        project: Project name for saving results
        name: Experiment name
        **kwargs: Additional training arguments
        
    Returns:
        Dictionary containing training results
    """
    # Validate dataset
    dataset_path = Path(dataset_yaml)
    validate_dataset(dataset_path)
    
    # Load pretrained model
    print(f"\n{'='*60}")
    print(f"Loading pretrained model: {model_name}")
    print(f"{'='*60}")
    model = YOLO(model_name)
    
    # Print model info
    print(f"\nModel architecture: {model_name}")
    print(f"Task: Object Detection")
    print(f"Classes to detect: peace, peace_inverted")
    
    # Training configuration
    training_config = {
        'data': str(dataset_path.absolute()),
        'epochs': epochs,
        'imgsz': imgsz,
        'batch': batch,
        'device': device,
        'project': project,
        'name': name,
        'exist_ok': True,
        'pretrained': True,
        'optimizer': 'AdamW',
        'verbose': True,
        'seed': 42,  # For reproducibility
        'deterministic': True,
        'save': True,
        'save_period': 10,  # Save checkpoint every 10 epochs
        'patience': 50,  # Early stopping patience
        'plots': True,
        'val': True,
    }
    
    # Merge with any additional kwargs
    training_config.update(kwargs)
    
    print(f"\n{'='*60}")
    print(f"Training Configuration")
    print(f"{'='*60}")
    for key, value in training_config.items():
        print(f"  {key}: {value}")
    
    # Train the model
    print(f"\n{'='*60}")
    print(f"Starting Training")
    print(f"{'='*60}")
    
    results = model.train(**training_config)
    
    print(f"\n{'='*60}")
    print(f"Training Complete!")
    print(f"{'='*60}")
    print(f"Results saved to: {project}/{name}")
    
    return results


def validate_model(
    model_path: str,
    dataset_yaml: str,
    device: str = "0"
) -> Dict[str, Any]:
    """
    Validate trained model on test set.
    
    Args:
        model_path: Path to trained model weights
        dataset_yaml: Path to dataset YAML configuration
        device: Device to use
        
    Returns:
        Validation results
    """
    print(f"\n{'='*60}")
    print(f"Validating Model")
    print(f"{'='*60}")
    print(f"Model: {model_path}")
    print(f"Dataset: {dataset_yaml}")
    
    model = YOLO(model_path)
    results = model.val(data=dataset_yaml, device=device)
    
    print(f"\nValidation Results:")
    print(f"  mAP50: {results.box.map50:.4f}")
    print(f"  mAP50-95: {results.box.map:.4f}")
    
    return results


def export_model(
    model_path: str,
    export_format: str = "onnx",
    imgsz: int = 640,
    **kwargs
):
    """
    Export trained model to different formats.
    
    Args:
        model_path: Path to trained model weights
        export_format: Export format (onnx, torchscript, tflite, etc.)
        imgsz: Input image size
        **kwargs: Additional export arguments
    """
    print(f"\n{'='*60}")
    print(f"Exporting Model")
    print(f"{'='*60}")
    print(f"Format: {export_format}")
    
    model = YOLO(model_path)
    export_path = model.export(format=export_format, imgsz=imgsz, **kwargs)
    
    print(f"Model exported to: {export_path}")
    return export_path


def main():
    parser = argparse.ArgumentParser(
        description="Fine-tune YOLO on peace gestures dataset"
    )
    
    # Required arguments
    parser.add_argument(
        "--dataset",
        type=str,
        default="yolo_peace_dataset/dataset.yaml",
        help="Path to dataset YAML configuration"
    )
    
    # Model arguments
    parser.add_argument(
        "--model",
        type=str,
        default="yolo11n.pt",
        choices=["yolo11n.pt", "yolo11s.pt", "yolo11m.pt", "yolo11l.pt", "yolo11x.pt"],
        help="YOLO model variant to use"
    )
    
    # Training arguments
    parser.add_argument(
        "--epochs",
        type=int,
        default=100,
        help="Number of training epochs"
    )
    parser.add_argument(
        "--batch",
        type=int,
        default=16,
        help="Batch size"
    )
    parser.add_argument(
        "--imgsz",
        type=int,
        default=640,
        help="Input image size"
    )
    parser.add_argument(
        "--device",
        type=str,
        default="0",
        help="Device to use (0 for GPU, cpu for CPU)"
    )
    
    # Output arguments
    parser.add_argument(
        "--project",
        type=str,
        default="yolo_peace_training",
        help="Project name for saving results"
    )
    parser.add_argument(
        "--name",
        type=str,
        default="peace_detector",
        help="Experiment name"
    )
    
    # Mode
    parser.add_argument(
        "--mode",
        type=str,
        default="train",
        choices=["train", "validate", "export"],
        help="Mode: train, validate, or export"
    )
    
    # Validation/export arguments
    parser.add_argument(
        "--weights",
        type=str,
        help="Path to trained weights for validation/export"
    )
    parser.add_argument(
        "--export_format",
        type=str,
        default="onnx",
        help="Export format (onnx, torchscript, tflite, etc.)"
    )
    
    args = parser.parse_args()
    
    if args.mode == "train":
        results = train_yolo_model(
            dataset_yaml=args.dataset,
            model_name=args.model,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device=args.device,
            project=args.project,
            name=args.name
        )
        
        # Print final metrics
        print("\n" + "="*60)
        print("TRAINING COMPLETE!")
        print("="*60)
        print(f"Best model saved to: {args.project}/{args.name}/weights/best.pt")
        print(f"Last model saved to: {args.project}/{args.name}/weights/last.pt")
        print("\nNext steps:")
        print(f"  1. Validate: python train_yolo_peace.py --mode validate --weights {args.project}/{args.name}/weights/best.pt")
        print(f"  2. Export: python train_yolo_peace.py --mode export --weights {args.project}/{args.name}/weights/best.pt")
    
    elif args.mode == "validate":
        if not args.weights:
            raise ValueError("--weights argument required for validation")
        
        validate_model(
            model_path=args.weights,
            dataset_yaml=args.dataset,
            device=args.device
        )
    
    elif args.mode == "export":
        if not args.weights:
            raise ValueError("--weights argument required for export")
        
        export_model(
            model_path=args.weights,
            export_format=args.export_format,
            imgsz=args.imgsz
        )


if __name__ == "__main__":
    main()

