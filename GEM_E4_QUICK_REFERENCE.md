# GEM E4 YOLO Detector - Quick Reference Card

## 🚀 Quick Start

### Test Your Setup
```bash
python test_gem_e4_setup.py
```

### Run Detector (Windows)
```bash
run_gem_e4_detector.bat
```

### Run Detector (Linux)
```bash
chmod +x run_gem_e4_detector.sh
./run_gem_e4_detector.sh
```

### Run with Python
```bash
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt
```

## ⚙️ Common Commands

### Basic Usage
```bash
# Default settings
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt

# With video recording
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt --save-video

# Custom camera
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt --camera 1
```

### Performance Tuning
```bash
# Fast mode (lower accuracy)
python gem_e4_yolo_detector.py --model yolo11s.pt --img-size 416 --conf 0.6

# Balanced mode
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt --img-size 640 --conf 0.5

# Accuracy mode (slower)
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt --img-size 640 --conf 0.4
```

### Headless Mode (No Display)
```bash
python gem_e4_yolo_detector.py \
    --model saved_models/multi_class_detector_best.pt \
    --no-display \
    --save-video
```

## 🎮 Keyboard Controls

| Key | Action |
|-----|--------|
| **Q** | Quit application |
| **S** | Save current frame |
| **P** | Pause/Resume |
| **R** | Reset statistics |

## 📊 Available Models

| Model | Path | Use Case |
|-------|------|----------|
| Custom Multi-Class | `saved_models/multi_class_detector_best.pt` | **Recommended** - Trained on your data |
| Best | `best.pt` | Alternative custom model |
| YOLO11s | `yolo11s.pt` | Pre-trained general purpose |

## 📷 Camera Setup

### USB Camera
```bash
--camera 0    # First USB camera
--camera 1    # Second USB camera
```

### IP Camera (RTSP)
```bash
--camera "rtsp://192.168.1.100:554/stream"
--camera "rtsp://user:pass@192.168.1.100:554/stream"
```

## 🔧 Configuration Parameters

| Parameter | Default | Range | Description |
|-----------|---------|-------|-------------|
| `--conf` | 0.5 | 0.0-1.0 | Confidence threshold |
| `--iou` | 0.4 | 0.0-1.0 | IoU threshold for NMS |
| `--img-size` | 640 | 320-1280 | Input image size |

### Confidence Threshold Guide
- **0.3-0.4**: More detections, more false positives
- **0.5**: Balanced (default)
- **0.6-0.7**: Fewer detections, higher confidence
- **0.8+**: Only very confident detections

### Image Size Guide
- **320**: Fastest, lowest accuracy
- **416**: Fast, good accuracy
- **640**: Balanced (default)
- **1280**: Slowest, best accuracy

## 📝 Log Files Location

```
gem_e4_logs/
└── session_YYYYMMDD_HHMMSS/
    ├── detections.jsonl      # All detections
    ├── performance.jsonl     # Performance metrics
    ├── events.txt            # System events
    ├── recording_*.mp4       # Video recording
    └── frame_*.jpg           # Saved frames
```

## 🐛 Common Issues

### Camera Not Working
```bash
# Check available cameras (Linux)
ls /dev/video*

# Try different camera ID
python gem_e4_yolo_detector.py --camera 1
```

### Low FPS
```bash
# Use smaller input size
python gem_e4_yolo_detector.py --img-size 416

# Use lighter model
python gem_e4_yolo_detector.py --model yolo11s.pt

# Disable display
python gem_e4_yolo_detector.py --no-display
```

### Model Not Found
```bash
# Check available models
ls *.pt
ls saved_models/*.pt

# Use correct path
python gem_e4_yolo_detector.py --model best.pt
```

## 📈 Performance Expectations

### With GPU (NVIDIA)
- **YOLOv8n/YOLO11n**: 100+ FPS
- **YOLOv8s/YOLO11s**: 80+ FPS
- **Custom Model**: 50-80 FPS

### With CPU
- **YOLOv8n/YOLO11n**: 15-20 FPS
- **YOLOv8s/YOLO11s**: 10-15 FPS
- **Custom Model**: 8-12 FPS

## 🔍 Viewing Logs

### Real-time Event Log
```bash
# Windows
type gem_e4_logs\session_*\events.txt

# Linux
tail -f gem_e4_logs/session_*/events.txt
```

### Parse Detection Logs
```bash
python -c "import json; [print(json.loads(line)) for line in open('gem_e4_logs/session_<timestamp>/detections.jsonl')]"
```

### Performance Statistics
```bash
python -c "import json, statistics; data = [json.loads(line) for line in open('gem_e4_logs/session_<timestamp>/performance.jsonl')]; print(f'Avg FPS: {statistics.mean([d[\"fps\"] for d in data]):.2f}')"
```

## 🎯 Recommended Settings by Scenario

### Development/Testing
```bash
python gem_e4_yolo_detector.py \
    --model saved_models/multi_class_detector_best.pt \
    --conf 0.5 \
    --save-video
```

### Production Deployment
```bash
python gem_e4_yolo_detector.py \
    --model saved_models/multi_class_detector_best.pt \
    --conf 0.6 \
    --img-size 640 \
    --no-display \
    --save-video
```

### High-Speed Testing
```bash
python gem_e4_yolo_detector.py \
    --model yolo11s.pt \
    --conf 0.6 \
    --img-size 416 \
    --no-display
```

### Debug Mode
```bash
python gem_e4_yolo_detector.py \
    --model saved_models/multi_class_detector_best.pt \
    --conf 0.3 \
    --img-size 640
```

## 📦 Installation Reminder

```bash
# Install required packages
pip install opencv-python numpy ultralytics torch

# Verify installation
python test_gem_e4_setup.py
```

## 📚 File Structure

```
ECE484_YoloV8/
├── gem_e4_yolo_detector.py          # Main detector script
├── test_gem_e4_setup.py             # Setup verification
├── run_gem_e4_detector.bat          # Windows launcher
├── run_gem_e4_detector.sh           # Linux launcher
├── gem_e4_config.json               # Configuration file
├── GEM_E4_DEPLOYMENT_GUIDE.md       # Full documentation
├── GEM_E4_QUICK_REFERENCE.md        # This file
└── saved_models/
    └── multi_class_detector_best.pt # Trained model
```

## 💡 Pro Tips

1. **Always test setup first**: Run `test_gem_e4_setup.py` before deployment
2. **Monitor performance**: Check FPS and inference time regularly
3. **Adjust confidence**: Start with 0.5, tune based on results
4. **Save important runs**: Use `--save-video` for critical sessions
5. **Check logs**: Review logs after each session for issues
6. **Use headless mode**: Disable display for better performance on deployment
7. **Backup models**: Keep copies of working models
8. **Update regularly**: Check for ultralytics updates

## 🆘 Emergency Stops

```bash
# Stop running detector
Press 'Q' or Ctrl+C

# Kill process (if frozen)
# Windows: Ctrl+Alt+Del → Task Manager
# Linux: killall python
```

## 📞 Support Checklist

Before asking for help:
1. ✓ Ran `test_gem_e4_setup.py`
2. ✓ Checked camera connection
3. ✓ Verified model exists
4. ✓ Reviewed error logs
5. ✓ Tried different parameters
6. ✓ Checked system resources (RAM, GPU)

## 🔗 Useful Links

- **Full Guide**: `GEM_E4_DEPLOYMENT_GUIDE.md`
- **YOLO Docs**: https://docs.ultralytics.com/
- **OpenCV Docs**: https://docs.opencv.org/

---

**Version**: 1.0 | **Last Updated**: November 11, 2025

