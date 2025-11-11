"""
Check if all required packages are installed for camera testing.
"""

import sys


def check_package(package_name, import_name=None):
    """Check if a package is installed."""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✓ {package_name} is installed")
        return True
    except ImportError:
        print(f"✗ {package_name} is NOT installed")
        return False


def check_cuda():
    """Check if CUDA is available for PyTorch."""
    try:
        import torch
        if torch.cuda.is_available():
            print(f"✓ CUDA is available (GPU: {torch.cuda.get_device_name(0)})")
            return True
        else:
            print("⚠ CUDA is NOT available (will use CPU)")
            return False
    except ImportError:
        return False


def main():
    print("="*60)
    print("Checking Requirements for YOLO Camera Testing")
    print("="*60)
    print()
    
    print(f"Python version: {sys.version}")
    print()
    
    print("Required packages:")
    print("-" * 60)
    
    packages = [
        ("ultralytics", "ultralytics"),
        ("opencv-python", "cv2"),
        ("numpy", "numpy"),
        ("torch", "torch"),
    ]
    
    all_installed = True
    for package_name, import_name in packages:
        if not check_package(package_name, import_name):
            all_installed = False
    
    print()
    print("GPU Support:")
    print("-" * 60)
    check_cuda()
    
    print()
    print("="*60)
    
    if all_installed:
        print("✓ All required packages are installed!")
        print("\nYou can now run:")
        print("  python quick_camera_test.py")
        print("  or")
        print("  python real_time_performance_test.py --model best.pt")
    else:
        print("✗ Some packages are missing!")
        print("\nTo install missing packages, run:")
        print("  pip install ultralytics opencv-python numpy torch")
        print("\nFor GPU support (recommended):")
        print("  Visit: https://pytorch.org/get-started/locally/")
    
    print("="*60)


if __name__ == "__main__":
    main()


