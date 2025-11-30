# GEM E4 YOLO Deployment Package

This directory contains all files needed to deploy YOLO object detection on the GEM E4 autonomous vehicle.

## 📁 Directory Structure

```
gem_e4_deployment/
├── README.md                      # This file
├── gem_e4_yolo_detector.py        # Main detector script
├── test_gem_e4_setup.py           # Setup verification script
├── gem_e4_config.json             # Configuration file
├── docs/                          # Documentation
│   ├── GEM_E4_DEPLOYMENT_GUIDE.md # Complete deployment guide
│   └── GEM_E4_QUICK_REFERENCE.md  # Quick reference card
└── scripts/                       # Launcher scripts
    ├── run_gem_e4_detector.bat    # Windows launcher
    └── run_gem_e4_detector.sh     # Linux launcher
```

## 🚀 Quick Start

### 1. Test Your Setup

```bash
# Run the setup test first
python test_gem_e4_setup.py
```

### 2. Run the Detector

**Windows:**
```bash
cd scripts
run_gem_e4_detector.bat
```

**Linux/Unix:**
```bash
cd scripts
chmod +x run_gem_e4_detector.sh
./run_gem_e4_detector.sh
```

**Direct Python:**
```bash
python gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt
```

## 📚 Documentation

- **Full Guide**: See `docs/GEM_E4_DEPLOYMENT_GUIDE.md` for complete documentation
- **Quick Reference**: See `docs/GEM_E4_QUICK_REFERENCE.md` for command examples

## 🎯 Key Features

- Real-time object detection optimized for autonomous vehicles
- Automatic camera reconnection and error recovery
- Comprehensive logging (detections, performance, events)
- Video recording capability
- Performance monitoring (FPS, inference time, detection counts)
- Support for USB and IP cameras
- Headless operation mode for embedded deployment

## ⚙️ Configuration

Edit `gem_e4_config.json` to customize:
- Model path and parameters
- Camera settings
- Logging options
- Display preferences
- Performance targets

## 🔧 Requirements

- Python 3.8+
- OpenCV (cv2)
- NumPy
- Ultralytics YOLO
- PyTorch

Install with:
```bash
pip install opencv-python numpy ultralytics torch
```

## 📊 Available Models

Models are located in the parent `saved_models/` directory:
- `multi_class_detector_best.pt` - Custom trained model (recommended)
- `best.pt` - Alternative trained model
- `yolo11s.pt` - Pre-trained YOLO11 model

## 🎮 Runtime Controls

While running:
- Press **Q** to quit
- Press **S** to save current frame
- Press **P** to pause/resume
- Press **R** to reset statistics

## 📝 Logs

Logs are saved in `../gem_e4_logs/` with timestamped session directories containing:
- `detections.jsonl` - Detection results
- `performance.jsonl` - Performance metrics
- `events.txt` - System events
- Video recordings (if enabled)
- Saved frames

## 🐛 Troubleshooting

Common issues and solutions are documented in `docs/GEM_E4_DEPLOYMENT_GUIDE.md`.

Quick fixes:
- **Camera not found**: Try different camera ID or check connections
- **Low FPS**: Reduce `--img-size` or use smaller model
- **Model not found**: Check model path relative to script location

## 📞 Support

For detailed help:
1. Review `docs/GEM_E4_DEPLOYMENT_GUIDE.md`
2. Check `docs/GEM_E4_QUICK_REFERENCE.md`
3. Run `test_gem_e4_setup.py` to verify configuration
4. Review logs in `../gem_e4_logs/`

## 🔗 Related Files

Parent directory contains:
- `saved_models/` - Trained YOLO models
- `ultralytics/` - YOLO framework
- Training scripts and tools

---

**Version**: 1.0  
**Last Updated**: November 11, 2025  
**Compatible with**: GEM E4 Autonomous Vehicle




