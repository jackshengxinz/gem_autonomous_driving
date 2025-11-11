"""
Test script to verify GEM E4 YOLO setup
Checks dependencies, camera, and model availability.
"""

import sys
from pathlib import Path


def check_imports():
    """Check if required packages are installed."""
    print("="*70)
    print("CHECKING DEPENDENCIES")
    print("="*70)
    
    required = {
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        'ultralytics': 'ultralytics',
        'torch': 'torch'
    }
    
    missing = []
    for module, package in required.items():
        try:
            __import__(module)
            print(f"✓ {package}")
        except ImportError:
            print(f"✗ {package} - NOT FOUND")
            missing.append(package)
    
    if missing:
        print(f"\nMissing packages: {', '.join(missing)}")
        print(f"Install with: pip install {' '.join(missing)}")
        return False
    
    print("\n✓ All dependencies installed")
    return True


def check_cuda():
    """Check CUDA availability."""
    print("\n" + "="*70)
    print("CHECKING GPU SUPPORT")
    print("="*70)
    
    try:
        import torch
        
        cuda_available = torch.cuda.is_available()
        print(f"CUDA Available: {cuda_available}")
        
        if cuda_available:
            print(f"CUDA Version: {torch.version.cuda}")
            print(f"GPU Device: {torch.cuda.get_device_name(0)}")
            print(f"GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
            print("\n✓ GPU acceleration available")
        else:
            print("⚠ No GPU detected - will use CPU (slower)")
    
    except Exception as e:
        print(f"✗ Error checking CUDA: {e}")


def check_models():
    """Check if models are available."""
    print("\n" + "="*70)
    print("CHECKING MODELS")
    print("="*70)
    
    models = [
        "saved_models/multi_class_detector_best.pt",
        "best.pt",
        "yolo11s.pt"
    ]
    
    found = []
    for model_path in models:
        path = Path(model_path)
        if path.exists():
            size_mb = path.stat().st_size / (1024 * 1024)
            print(f"✓ {model_path} ({size_mb:.1f} MB)")
            found.append(model_path)
        else:
            print(f"✗ {model_path} - NOT FOUND")
    
    if not found:
        print("\n✗ No models found!")
        print("Please ensure at least one model file is available.")
        return False
    
    print(f"\n✓ Found {len(found)} model(s)")
    return True


def check_camera():
    """Check camera availability."""
    print("\n" + "="*70)
    print("CHECKING CAMERA")
    print("="*70)
    
    try:
        import cv2
        
        # Try to open camera
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("✗ Cannot open camera 0")
            print("\nTroubleshooting:")
            print("  - Check camera is connected")
            print("  - Try a different camera ID (1, 2, etc.)")
            print("  - Check camera permissions")
            return False
        
        # Get camera properties
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        
        print(f"✓ Camera 0 detected")
        print(f"  Resolution: {width}x{height}")
        print(f"  FPS: {fps}")
        
        # Try to read a frame
        ret, frame = cap.read()
        if ret and frame is not None:
            print(f"  Frame shape: {frame.shape}")
            print("\n✓ Camera is working")
        else:
            print("\n⚠ Camera detected but cannot read frames")
        
        cap.release()
        return True
    
    except Exception as e:
        print(f"✗ Error checking camera: {e}")
        return False


def test_model_loading():
    """Test loading a YOLO model."""
    print("\n" + "="*70)
    print("TESTING MODEL LOADING")
    print("="*70)
    
    try:
        from ultralytics import YOLO
        
        # Find first available model
        models = [
            "saved_models/multi_class_detector_best.pt",
            "best.pt",
            "yolo11s.pt"
        ]
        
        model_path = None
        for path in models:
            if Path(path).exists():
                model_path = path
                break
        
        if not model_path:
            print("✗ No model available for testing")
            return False
        
        print(f"Loading model: {model_path}")
        model = YOLO(model_path)
        
        # Get model info
        try:
            names = model.names
            if isinstance(names, dict):
                print(f"✓ Model loaded successfully")
                print(f"  Classes: {list(names.values())}")
                print(f"  Number of classes: {len(names)}")
            else:
                print("✓ Model loaded (class info not available)")
        except Exception:
            print("✓ Model loaded (cannot extract class info)")
        
        return True
    
    except Exception as e:
        print(f"✗ Error loading model: {e}")
        return False


def print_summary(checks):
    """Print summary of checks."""
    print("\n" + "="*70)
    print("SETUP SUMMARY")
    print("="*70)
    
    total = len(checks)
    passed = sum(checks.values())
    
    for name, status in checks.items():
        symbol = "✓" if status else "✗"
        print(f"{symbol} {name}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n✓ System ready for deployment!")
        print("\nRun the detector with:")
        print("  python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt")
        print("\nOr use the launcher:")
        print("  run_gem_e4_detector.bat (Windows)")
        print("  ./run_gem_e4_detector.sh (Linux)")
    else:
        print("\n⚠ Some checks failed. Please resolve the issues above.")
    
    print("="*70)


def main():
    """Run all tests."""
    print("\n" + "="*70)
    print("GEM E4 YOLO DETECTOR - SETUP TEST")
    print("="*70 + "\n")
    
    checks = {
        'Dependencies': check_imports(),
        'Models': check_models(),
        'Camera': check_camera(),
        'Model Loading': False  # Will be updated
    }
    
    # Only test GPU if dependencies are installed
    if checks['Dependencies']:
        check_cuda()
    
    # Only test model loading if dependencies and models are available
    if checks['Dependencies'] and checks['Models']:
        checks['Model Loading'] = test_model_loading()
    
    print_summary(checks)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

