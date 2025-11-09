"""
Train YOLO model on combined dataset: gestures, stop signs, and traffic cones.
Multi-class object detection with transfer learning.
"""

from pathlib import Path
from typing import Optional, Dict, Any, List
import argparse

from ultralytics import YOLO
import yaml


def validate_combined_dataset(dataset_yaml: Path) -> Dict:
    """
    Validate combined dataset configuration.
    
    Args:
        dataset_yaml: Path to dataset YAML file
        
    Returns:
        Dataset configuration dictionary
    """
    if not dataset_yaml.exists():
        raise FileNotFoundError(f"Dataset config not found: {dataset_yaml}")
    
    with open(dataset_yaml, 'r') as f:
        config = yaml.safe_load(f)
    
    dataset_root = Path(config['path'])
    train_path = dataset_root / config['train']
    val_path = dataset_root / config['val']
    
    if not train_path.exists():
        raise FileNotFoundError(f"Training images not found: {train_path}")
    
    if not val_path.exists():
        raise FileNotFoundError(f"Validation images not found: {val_path}")
    
    # Count images
    train_images = len(list(train_path.glob("*.jpg"))) + len(list(train_path.glob("*.png")))
    val_images = len(list(val_path.glob("*.jpg"))) + len(list(val_path.glob("*.png")))
    
    print(f"Dataset validated successfully")
    print(f"  Train images: {train_images}")
    print(f"  Val images: {val_images}")
    print(f"  Classes ({len(config['names'])}): {list(config['names'].values())}")
    
    return config


def train_combined_detector(
    dataset_yaml: str,
    model_name: str = "yolo11s.pt",
    epochs: int = 150,
    imgsz: int = 640,
    batch: int = 16,
    device: str = "0",
    project: str = "combined_detector_training",
    name: str = "multi_class_detector",
    **kwargs
) -> Dict[str, Any]:
    """
    Train YOLO model on combined multi-class dataset.
    
    Args:
        dataset_yaml: Path to dataset YAML configuration
        model_name: YOLO model to use
        epochs: Number of training epochs
        imgsz: Input image size
        batch: Batch size
        device: Device to use
        project: Project name
        name: Experiment name
        **kwargs: Additional training arguments
        
    Returns:
        Training results
    """
    # Validate dataset
    dataset_path = Path(dataset_yaml)
    config = validate_combined_dataset(dataset_path)
    
    num_classes = len(config['names'])
    
    print(f"\n{'='*60}")
    print(f"Loading pretrained model: {model_name}")
    print(f"{'='*60}")
    print(f"Target classes: {num_classes}")
    print(f"  0: gesture")
    print(f"  1: stop_sign")
    print(f"  2: traffic_cone")
    
    # Load model
    model = YOLO(model_name)
    
    # Training configuration optimized for multi-class detection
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
        'lr0': 0.001,  # Initial learning rate (reduced from 0.01 to prevent NaN)
        'lrf': 0.01,  # Final learning rate factor
        'momentum': 0.937,
        'weight_decay': 0.0005,
        'warmup_epochs': 3.0,
        'warmup_momentum': 0.8,
        'warmup_bias_lr': 0.1,
        'box': 7.5,  # Box loss gain
        'cls': 0.5,  # Class loss gain
        'dfl': 1.5,  # DFL loss gain
        'close_mosaic': 10,  # Disable mosaic in last 10 epochs
        'pose': 12.0,
        'kobj': 1.0,
        'label_smoothing': 0.0,
        'nbs': 64,
        'hsv_h': 0.015,  # HSV-Hue augmentation
        'hsv_s': 0.7,    # HSV-Saturation augmentation
        'hsv_v': 0.4,    # HSV-Value augmentation
        'degrees': 0.0,  # Rotation augmentation
        'translate': 0.1,  # Translation augmentation
        'scale': 0.3,    # Scale augmentation (reduced to prevent NaN)
        'shear': 0.0,    # Shear augmentation
        'perspective': 0.0,  # Perspective augmentation
        'flipud': 0.0,   # Vertical flip probability
        'fliplr': 0.5,   # Horizontal flip probability
        'mosaic': 0.5,   # Mosaic augmentation probability (reduced to prevent NaN)
        'mixup': 0.0,    # Mixup augmentation probability
        'copy_paste': 0.0,  # Copy-paste augmentation
        'verbose': True,
        'seed': 42,
        'deterministic': True,
        'save': True,
        'save_period': 10,
        'patience': 50,
        'plots': True,
        'val': True,
        'amp': True,  # Automatic Mixed Precision
        'fraction': 1.0,  # Use full dataset
        'profile': False,
        'freeze': None,  # Freeze layers (None = train all)
        'multi_scale': False,  # Multi-scale training
        'overlap_mask': True,
        'mask_ratio': 4,
        'dropout': 0.0,
        'workers': 8,
        'cache': False,  # Cache images for faster training (uses more RAM)
    }
    
    # Merge with additional kwargs
    training_config.update(kwargs)
    
    print(f"\n{'='*60}")
    print(f"Training Configuration")
    print(f"{'='*60}")
    for key, value in sorted(training_config.items()):
        print(f"  {key}: {value}")
    
    # Train
    print(f"\n{'='*60}")
    print(f"Starting Training")
    print(f"{'='*60}")
    print(f"Multi-class detection: gestures + traffic objects")
    
    results = model.train(**training_config)
    
    print(f"\n{'='*60}")
    print(f"Training Complete!")
    print(f"{'='*60}")
    print(f"Results saved to: {project}/{name}")
    
    return results


def validate_detector(
    model_path: str,
    dataset_yaml: str,
    device: str = "0",
    imgsz: int = 640,
    batch: int = 16
) -> Dict[str, Any]:
    """
    Validate trained multi-class detector.
    
    Args:
        model_path: Path to trained weights
        dataset_yaml: Path to dataset config
        device: Device to use
        imgsz: Image size
        batch: Batch size
        
    Returns:
        Validation results
    """
    print(f"\n{'='*60}")
    print(f"Validating Multi-Class Detector")
    print(f"{'='*60}")
    print(f"Model: {model_path}")
    print(f"Dataset: {dataset_yaml}")
    
    model = YOLO(model_path)
    results = model.val(
        data=dataset_yaml,
        device=device,
        imgsz=imgsz,
        batch=batch,
        verbose=True
    )
    
    print(f"\nValidation Results:")
    print(f"  mAP50: {results.box.map50:.4f}")
    print(f"  mAP50-95: {results.box.map:.4f}")
    
    # Per-class metrics
    if hasattr(results.box, 'maps'):
        class_names = ['gesture', 'stop_sign', 'traffic_cone']
        print(f"\nPer-class mAP50:")
        for i, (name, map_val) in enumerate(zip(class_names, results.box.maps)):
            print(f"    {name}: {map_val:.4f}")
    
    return results


def test_inference(
    model_path: str,
    test_images: List[str],
    conf_threshold: float = 0.25,
    save_dir: str = "inference_results"
):
    """
    Test inference on sample images.
    
    Args:
        model_path: Path to trained model
        test_images: List of test image paths
        conf_threshold: Confidence threshold
        save_dir: Directory to save results
    """
    print(f"\n{'='*60}")
    print(f"Testing Inference")
    print(f"{'='*60}")
    
    model = YOLO(model_path)
    
    class_names = {
        0: 'gesture',
        1: 'stop_sign',
        2: 'traffic_cone'
    }
    
    save_path = Path(save_dir)
    save_path.mkdir(exist_ok=True)
    
    for img_path in test_images:
        print(f"\nProcessing: {img_path}")
        
        results = model.predict(
            source=img_path,
            conf=conf_threshold,
            save=True,
            project=save_dir,
            name="predictions"
        )
        
        # Print detections
        for result in results:
            boxes = result.boxes
            if len(boxes) > 0:
                print(f"  Detections: {len(boxes)}")
                for box in boxes:
                    cls = int(box.cls[0])
                    conf = float(box.conf[0])
                    class_name = class_names.get(cls, f"class_{cls}")
                    print(f"    {class_name}: {conf:.2f}")
            else:
                print(f"  No detections")


def main():
    parser = argparse.ArgumentParser(
        description="Train combined multi-class detector"
    )
    
    # Dataset
    parser.add_argument(
        "--dataset",
        type=str,
        default="data/combined_dataset/dataset.yaml",
        help="Path to combined dataset YAML"
    )
    
    # Model
    parser.add_argument(
        "--model",
        type=str,
        default="yolo11s.pt",
        choices=["yolo11n.pt", "yolo11s.pt", "yolo11m.pt", "yolo11l.pt", "yolo11x.pt"],
        help="YOLO model variant"
    )
    
    # Training
    parser.add_argument(
        "--epochs",
        type=int,
        default=150,
        help="Number of epochs"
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
        help="Image size"
    )
    parser.add_argument(
        "--device",
        type=str,
        default="0",
        help="Device (0 for GPU, cpu for CPU)"
    )
    parser.add_argument(
        "--project",
        type=str,
        default="combined_detector_training",
        help="Project name"
    )
    parser.add_argument(
        "--name",
        type=str,
        default="multi_class_detector",
        help="Experiment name"
    )
    
    # Mode
    parser.add_argument(
        "--mode",
        type=str,
        default="train",
        choices=["train", "validate", "test"],
        help="Mode: train, validate, or test"
    )
    
    # Validation/test
    parser.add_argument(
        "--weights",
        type=str,
        help="Path to weights for validation/test"
    )
    parser.add_argument(
        "--test_images",
        type=str,
        nargs="+",
        help="Test image paths for inference"
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="Confidence threshold for inference"
    )
    
    args = parser.parse_args()
    
    if args.mode == "train":
        results = train_combined_detector(
            dataset_yaml=args.dataset,
            model_name=args.model,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device=args.device,
            project=args.project,
            name=args.name
        )
        
        print("\n" + "="*60)
        print("TRAINING COMPLETE!")
        print("="*60)
        print(f"Best model: {args.project}/{args.name}/weights/best.pt")
        print(f"Last model: {args.project}/{args.name}/weights/last.pt")
        print("\nNext steps:")
        print(f"  Validate: python train_combined_detector.py --mode validate --weights {args.project}/{args.name}/weights/best.pt")
        print(f"  Test: python train_combined_detector.py --mode test --weights {args.project}/{args.name}/weights/best.pt --test_images image1.jpg image2.jpg")
    
    elif args.mode == "validate":
        if not args.weights:
            raise ValueError("--weights required for validation")
        
        validate_detector(
            model_path=args.weights,
            dataset_yaml=args.dataset,
            device=args.device,
            imgsz=args.imgsz,
            batch=args.batch
        )
    
    elif args.mode == "test":
        if not args.weights:
            raise ValueError("--weights required for testing")
        if not args.test_images:
            raise ValueError("--test_images required for testing")
        
        test_inference(
            model_path=args.weights,
            test_images=args.test_images,
            conf_threshold=args.conf
        )


if __name__ == "__main__":
    main()

