# GEM E4 Deployment Package - Summary

## 📦 Package Contents

All files for deploying YOLO on the **GEM E4 Linux system** have been organized into this directory.

### Directory Structure

```
gem_e4_deployment/
├── README.md                           # Package overview
├── DEPLOYMENT_SUMMARY.md               # This file
│
├── gem_e4_yolo_detector.py             # Main detector script
├── test_gem_e4_setup.py                # Setup verification tool
├── gem_e4_config.json                  # Configuration file
│
├── docs/                               # Documentation
│   ├── GEM_E4_DEPLOYMENT_GUIDE.md      # Complete deployment guide
│   ├── GEM_E4_LINUX_DEPLOYMENT.md      # Linux-specific guide ⭐
│   └── GEM_E4_QUICK_REFERENCE.md       # Quick reference card
│
└── scripts/                            # Launcher scripts
    ├── run_gem_e4_detector.sh          # Linux launcher ⭐
    ├── run_gem_e4_detector.bat         # Windows launcher (for dev)
    └── setup_gem_e4_linux.sh           # Automated Linux setup ⭐
```

⭐ = Most important for GEM E4 (Linux system)

## 🐧 For GEM E4 Linux System

Since the GEM E4 runs **Linux**, focus on these files:

### Essential Files for GEM E4:
1. **`gem_e4_yolo_detector.py`** - Main detector
2. **`scripts/setup_gem_e4_linux.sh`** - Automated setup
3. **`scripts/run_gem_e4_detector.sh`** - Easy launcher
4. **`docs/GEM_E4_LINUX_DEPLOYMENT.md`** - Linux deployment guide

### Windows Files (for development):
- `run_gem_e4_detector.bat` - Only for testing on Windows before deployment

## 🚀 Deployment to GEM E4 (Step-by-Step)

### Step 1: Transfer Files to GEM E4

From your development machine (this Windows machine):

```bash
# Using SCP (replace with actual GEM E4 IP and username)
scp -r gem_e4_deployment/ user@<GEM-E4-IP>:/home/user/

# Copy model files
scp -r ../saved_models/ user@<GEM-E4-IP>:/home/user/saved_models/
```

Or use a USB drive:
1. Copy `gem_e4_deployment` folder to USB
2. Copy `saved_models` folder to USB
3. Transfer to GEM E4 and place in home directory

### Step 2: Run Automated Setup on GEM E4

SSH into the GEM E4:

```bash
ssh user@<GEM-E4-IP>
```

Then run the setup script:

```bash
cd ~/gem_e4_deployment/scripts
chmod +x setup_gem_e4_linux.sh
./setup_gem_e4_linux.sh
```

This script will:
- ✅ Check system requirements
- ✅ Create virtual environment
- ✅ Install dependencies (OpenCV, PyTorch, Ultralytics)
- ✅ Set camera permissions
- ✅ Verify model files
- ✅ Run setup test

### Step 3: Run Detector on GEM E4

```bash
cd ~/gem_e4_deployment

# Activate virtual environment
source venv/bin/activate

# Run detector
python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt --no-display
```

Or use the launcher:

```bash
cd ~/gem_e4_deployment/scripts
./run_gem_e4_detector.sh
```

## 📋 Key Features

### Main Detector (`gem_e4_yolo_detector.py`)

✅ **Linux-optimized** object detection  
✅ Real-time inference with performance monitoring  
✅ Automatic camera reconnection  
✅ Comprehensive JSON logging  
✅ Video recording capability  
✅ Headless operation mode (no display needed)  
✅ Support for USB and IP cameras  

### Setup Script (`scripts/setup_gem_e4_linux.sh`)

✅ Automated dependency installation  
✅ Virtual environment creation  
✅ Camera permission setup  
✅ Model verification  
✅ System compatibility check  

### Documentation

✅ **Linux Deployment Guide** - Complete Linux-specific instructions  
✅ **Quick Reference** - Common commands and examples  
✅ **Full Guide** - Comprehensive documentation  

## 🎯 Recommended Configuration for GEM E4

```bash
python3 gem_e4_yolo_detector.py \
    --model ../saved_models/multi_class_detector_best.pt \
    --camera 0 \
    --conf 0.6 \
    --iou 0.4 \
    --img-size 640 \
    --no-display \
    --save-video
```

### Configuration Explained:
- `--model`: Your custom-trained model
- `--camera 0`: First USB camera (change if different)
- `--conf 0.6`: 60% confidence threshold (adjust as needed)
- `--img-size 640`: Standard size (use 416 for faster FPS)
- `--no-display`: Headless mode (no GUI required)
- `--save-video`: Record annotated video

## 📊 Expected Performance on GEM E4

Performance depends on the embedded computer in GEM E4:

| Platform Type | Expected FPS | Notes |
|--------------|--------------|-------|
| x86 CPU (i5/i7) | 10-20 FPS | Standard CPU performance |
| NVIDIA Jetson Xavier | 35-70 FPS | Good GPU acceleration |
| NVIDIA Jetson Orin | 70-100+ FPS | Excellent performance |
| ARM CPU | 5-10 FPS | May need optimization |

Tips for better FPS:
- Use `--img-size 416` or `--img-size 320`
- Increase confidence threshold `--conf 0.7`
- Use lighter model if available (e.g., yolo11n.pt)

## 🔧 Common Tasks

### Start Detector
```bash
cd ~/gem_e4_deployment
source venv/bin/activate  # If using venv
python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt --no-display
```

### Test Camera
```bash
# List cameras
ls /dev/video*

# Test with v4l-utils
v4l2-ctl --list-devices

# Quick OpenCV test
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('OK' if cap.isOpened() else 'FAILED'); cap.release()"
```

### Check Logs
```bash
# View event log
tail -f ../gem_e4_logs/session_*/events.txt

# Check performance
tail -f ../gem_e4_logs/session_*/performance.jsonl
```

### Auto-Start on Boot
See `docs/GEM_E4_LINUX_DEPLOYMENT.md` for systemd service setup

## 📝 Files Modified for GEM E4

The launcher scripts automatically:
- Navigate to correct directory
- Use relative paths to model files
- Can run from any location

## 🆘 Troubleshooting

### Issue: Camera not accessible
```bash
# Solution: Add user to video group
sudo usermod -a -G video $USER
# Then logout/login
```

### Issue: Low FPS
```bash
# Solution: Reduce image size
python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt --img-size 416 --no-display
```

### Issue: Module not found
```bash
# Solution: Activate virtual environment
source ~/gem_e4_deployment/venv/bin/activate
```

### Issue: Model not found
```bash
# Solution: Check model path
ls ~/saved_models/*.pt
# Update command with correct path
```

## 📚 Documentation Guide

1. **Start here**: `README.md` - Package overview
2. **Linux setup**: `docs/GEM_E4_LINUX_DEPLOYMENT.md` - Complete Linux guide
3. **Quick commands**: `docs/GEM_E4_QUICK_REFERENCE.md` - Command reference
4. **Full details**: `docs/GEM_E4_DEPLOYMENT_GUIDE.md` - Comprehensive guide

## ✅ Pre-Deployment Checklist

Before deploying to GEM E4:

- [ ] Files copied to GEM E4 Linux system
- [ ] Model files transferred to `~/saved_models/`
- [ ] Setup script executed successfully
- [ ] Dependencies installed
- [ ] Camera tested and working
- [ ] Test run completed successfully
- [ ] Performance is acceptable (check FPS)
- [ ] Logging works correctly
- [ ] Configuration optimized

## 🎓 Next Steps

1. **Transfer files** to GEM E4 using SCP or USB
2. **Run setup script**: `./scripts/setup_gem_e4_linux.sh`
3. **Test detector**: `python3 test_gem_e4_setup.py`
4. **Deploy**: Start using the detector on GEM E4
5. **Monitor**: Check logs and performance
6. **Optimize**: Adjust parameters based on results

## 📞 Support

For issues:
1. Check `docs/GEM_E4_LINUX_DEPLOYMENT.md` troubleshooting section
2. Run `test_gem_e4_setup.py` to diagnose problems
3. Review logs in `../gem_e4_logs/`
4. Check system resources (CPU, GPU, memory)

---

**Target Platform**: GEM E4 Autonomous Vehicle (Linux)  
**Package Version**: 1.0  
**Last Updated**: November 11, 2025  

**Ready for deployment! 🚀**




