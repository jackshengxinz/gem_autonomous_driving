# GEM E4 Deployment - Quick Access

> ⚠️ **Important**: The GEM E4 uses a **Linux system**. See Linux-specific deployment guide below.

## 📦 Location

All GEM E4 deployment files have been organized in:

```
gem_e4_deployment/
```

## 🚀 Quick Start

### On GEM E4 (Linux) - Recommended

**Step 1: Transfer files to GEM E4**
```bash
# From this Windows machine, copy to GEM E4
scp -r gem_e4_deployment/ user@<GEM-E4-IP>:/home/user/
scp -r saved_models/ user@<GEM-E4-IP>:/home/user/saved_models/
```

**Step 2: Run automated setup on GEM E4**
```bash
# SSH into GEM E4
ssh user@<GEM-E4-IP>

# Run setup script
cd ~/gem_e4_deployment/scripts
chmod +x setup_gem_e4_linux.sh
./setup_gem_e4_linux.sh
```

**Step 3: Run detector**
```bash
cd ~/gem_e4_deployment/scripts
./run_gem_e4_detector.sh
```

### On Windows (For Development/Testing Only)
```bash
cd gem_e4_deployment\scripts
run_gem_e4_detector.bat
```

## 📚 Documentation

Complete documentation is available in the `gem_e4_deployment/docs/` directory:

- **🐧 Linux Deployment Guide** (GEM E4): `gem_e4_deployment/docs/GEM_E4_LINUX_DEPLOYMENT.md` ⭐
- **Full Deployment Guide**: `gem_e4_deployment/docs/GEM_E4_DEPLOYMENT_GUIDE.md`
- **Quick Reference**: `gem_e4_deployment/docs/GEM_E4_QUICK_REFERENCE.md`
- **Deployment Summary**: `gem_e4_deployment/DEPLOYMENT_SUMMARY.md`
- **Package README**: `gem_e4_deployment/README.md`

⭐ = **Most important for GEM E4 (Linux system)**

## 📁 Complete Structure

```
ECE484_YoloV8/
├── gem_e4_deployment/              # ← GEM E4 deployment package
│   ├── README.md                   # Package overview
│   ├── DEPLOYMENT_SUMMARY.md       # Deployment summary
│   ├── gem_e4_yolo_detector.py     # Main detector script
│   ├── test_gem_e4_setup.py        # Setup verification
│   ├── gem_e4_config.json          # Configuration file
│   ├── docs/                       # Documentation
│   │   ├── GEM_E4_LINUX_DEPLOYMENT.md    # Linux guide ⭐
│   │   ├── GEM_E4_DEPLOYMENT_GUIDE.md    # Full guide
│   │   └── GEM_E4_QUICK_REFERENCE.md     # Quick reference
│   └── scripts/                    # Launcher scripts
│       ├── setup_gem_e4_linux.sh   # Linux setup script ⭐
│       ├── run_gem_e4_detector.sh  # Linux launcher ⭐
│       └── run_gem_e4_detector.bat # Windows (dev only)
├── saved_models/                   # Trained models
│   └── multi_class_detector_best.pt
├── gem_e4_logs/                    # Runtime logs (created automatically)
└── [other project files...]
```

⭐ = Files specific to GEM E4 Linux system

## 🎯 What's Included

The GEM E4 deployment package includes:

1. **Main Detector** (`gem_e4_yolo_detector.py`)
   - Real-time object detection
   - Automatic error recovery
   - Comprehensive logging
   - Video recording
   - Performance monitoring

2. **Setup Test** (`test_gem_e4_setup.py`)
   - Verify dependencies
   - Test camera
   - Check models
   - Validate configuration

3. **Launcher Scripts** (`scripts/`)
   - Windows batch file
   - Linux/Unix shell script
   - Pre-configured settings

4. **Documentation** (`docs/`)
   - Complete deployment guide
   - Quick reference card
   - Troubleshooting tips
   - Configuration examples

5. **Configuration** (`gem_e4_config.json`)
   - Customizable settings
   - Camera configuration
   - Performance tuning

## ⚡ Features

- ✅ Optimized for autonomous vehicle deployment
- ✅ USB and IP camera support
- ✅ Automatic camera reconnection
- ✅ Real-time performance metrics
- ✅ JSON logging for data analysis
- ✅ Headless operation mode
- ✅ Video recording capability
- ✅ Interactive controls (pause, save, reset)

## 🔧 Requirements

- Python 3.8+
- OpenCV, NumPy, PyTorch, Ultralytics
- Camera (USB or IP/RTSP)
- Trained YOLO model

## 📞 Getting Help

1. Review documentation in `gem_e4_deployment/docs/`
2. Run setup test: `python gem_e4_deployment/test_gem_e4_setup.py`
3. Check logs in `gem_e4_logs/`
4. Refer to troubleshooting section in deployment guide

---

**For complete information, see**: `gem_e4_deployment/README.md`

