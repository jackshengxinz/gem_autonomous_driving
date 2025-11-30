#!/bin/bash
# Automated setup script for GEM E4 Linux deployment

set -e  # Exit on error

echo "========================================"
echo "GEM E4 YOLO Detector - Linux Setup"
echo "========================================"
echo

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored messages
print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    print_error "This script is designed for Linux systems only"
    exit 1
fi

print_success "Running on Linux"

# Navigate to deployment directory
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
DEPLOY_DIR="$(dirname "$SCRIPT_DIR")"
cd "$DEPLOY_DIR" || exit 1

echo
echo "========================================"
echo "Step 1: Checking System Requirements"
echo "========================================"
echo

# Check Python version
if command -v python3 &> /dev/null; then
    PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
    print_success "Python 3 found: $PYTHON_VERSION"
else
    print_error "Python 3 not found"
    echo "Install with: sudo apt install python3 python3-pip"
    exit 1
fi

# Check pip
if command -v pip3 &> /dev/null; then
    print_success "pip3 found"
else
    print_error "pip3 not found"
    echo "Install with: sudo apt install python3-pip"
    exit 1
fi

# Check for camera devices
if ls /dev/video* 1> /dev/null 2>&1; then
    CAMERA_COUNT=$(ls /dev/video* | wc -l)
    print_success "Found $CAMERA_COUNT camera device(s)"
else
    print_info "No camera devices found at /dev/video*"
    echo "  This is okay if you're using an IP camera"
fi

# Check GPU
if command -v nvidia-smi &> /dev/null; then
    GPU_NAME=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n1)
    print_success "NVIDIA GPU detected: $GPU_NAME"
else
    print_info "No NVIDIA GPU detected (will use CPU)"
fi

echo
echo "========================================"
echo "Step 2: Setting Up Virtual Environment"
echo "========================================"
echo

# Ask user if they want to use virtual environment
read -p "Create virtual environment? (recommended) [Y/n]: " use_venv
use_venv=${use_venv:-Y}

if [[ "$use_venv" =~ ^[Yy]$ ]]; then
    if [ ! -d "venv" ]; then
        print_info "Creating virtual environment..."
        python3 -m venv venv
        print_success "Virtual environment created"
    else
        print_info "Virtual environment already exists"
    fi
    
    # Activate virtual environment
    source venv/bin/activate
    print_success "Virtual environment activated"
    PYTHON_CMD="$DEPLOY_DIR/venv/bin/python3"
    PIP_CMD="$DEPLOY_DIR/venv/bin/pip"
else
    print_info "Skipping virtual environment"
    PYTHON_CMD="python3"
    PIP_CMD="pip3"
fi

echo
echo "========================================"
echo "Step 3: Installing Dependencies"
echo "========================================"
echo

# Check if packages are already installed
print_info "Checking installed packages..."

PACKAGES_TO_INSTALL=()

# Check each package
for pkg in opencv-python numpy ultralytics torch; do
    if $PYTHON_CMD -c "import ${pkg//-/_}" 2>/dev/null; then
        print_success "$pkg already installed"
    else
        print_info "$pkg needs to be installed"
        PACKAGES_TO_INSTALL+=("$pkg")
    fi
done

# Install missing packages
if [ ${#PACKAGES_TO_INSTALL[@]} -gt 0 ]; then
    print_info "Installing: ${PACKAGES_TO_INSTALL[*]}"
    $PIP_CMD install --upgrade pip
    $PIP_CMD install "${PACKAGES_TO_INSTALL[@]}"
    print_success "Packages installed"
else
    print_success "All packages already installed"
fi

echo
echo "========================================"
echo "Step 4: Checking Camera Permissions"
echo "========================================"
echo

# Check if user is in video group
if groups $USER | grep -q '\bvideo\b'; then
    print_success "User $USER is in 'video' group"
else
    print_info "User $USER is NOT in 'video' group"
    read -p "Add $USER to 'video' group? (requires sudo) [Y/n]: " add_group
    add_group=${add_group:-Y}
    
    if [[ "$add_group" =~ ^[Yy]$ ]]; then
        sudo usermod -a -G video $USER
        print_success "User added to 'video' group"
        print_info "You may need to logout/login for changes to take effect"
    fi
fi

echo
echo "========================================"
echo "Step 5: Verifying Model Files"
echo "========================================"
echo

# Check for model files
MODEL_DIR="$DEPLOY_DIR/../saved_models"
if [ -d "$MODEL_DIR" ]; then
    MODELS_FOUND=$(find "$MODEL_DIR" -name "*.pt" | wc -l)
    if [ $MODELS_FOUND -gt 0 ]; then
        print_success "Found $MODELS_FOUND model file(s) in ../saved_models/"
        find "$MODEL_DIR" -name "*.pt" -exec basename {} \;
    else
        print_error "No model files (.pt) found in ../saved_models/"
    fi
else
    print_error "Model directory ../saved_models/ not found"
fi

echo
echo "========================================"
echo "Step 6: Making Scripts Executable"
echo "========================================"
echo

# Make shell scripts executable
chmod +x "$SCRIPT_DIR"/*.sh 2>/dev/null || true
print_success "Scripts made executable"

echo
echo "========================================"
echo "Step 7: Running Setup Test"
echo "========================================"
echo

read -p "Run setup test now? [Y/n]: " run_test
run_test=${run_test:-Y}

if [[ "$run_test" =~ ^[Yy]$ ]]; then
    $PYTHON_CMD test_gem_e4_setup.py
else
    print_info "Skipping setup test"
    echo "Run it later with: $PYTHON_CMD test_gem_e4_setup.py"
fi

echo
echo "========================================"
echo "Setup Complete!"
echo "========================================"
echo

print_success "GEM E4 YOLO Detector is ready to use"
echo
echo "Quick start commands:"
echo
echo "1. Test setup (if not done already):"
if [[ "$use_venv" =~ ^[Yy]$ ]]; then
    echo "   source venv/bin/activate"
fi
echo "   python3 test_gem_e4_setup.py"
echo
echo "2. Run detector with launcher:"
echo "   cd scripts"
echo "   ./run_gem_e4_detector.sh"
echo
echo "3. Run detector directly:"
if [[ "$use_venv" =~ ^[Yy]$ ]]; then
    echo "   source venv/bin/activate"
fi
echo "   python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt"
echo
echo "4. For headless operation (no display):"
echo "   python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt --no-display"
echo
echo "Documentation:"
echo "   Full guide: docs/GEM_E4_LINUX_DEPLOYMENT.md"
echo "   Quick ref:  docs/GEM_E4_QUICK_REFERENCE.md"
echo

if [[ "$use_venv" =~ ^[Yy]$ ]]; then
    print_info "Remember to activate virtual environment before running:"
    echo "   source $DEPLOY_DIR/venv/bin/activate"
fi

echo
print_success "Setup completed successfully!"




