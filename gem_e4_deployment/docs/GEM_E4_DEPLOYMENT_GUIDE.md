# GEM E4 YOLO Detector - Deployment Guide

## Overview

This guide provides instructions for deploying YOLO object detection on the GEM E4 autonomous vehicle. The system is optimized for real-time performance on embedded platforms with comprehensive logging and error handling.

## Features

- **Real-time Object Detection**: Optimized YOLO inference for autonomous vehicles
- **Robust Error Handling**: Automatic camera reconnection and error recovery
- **Comprehensive Logging**: Detection logs, performance metrics, and event tracking
- **Video Recording**: Optional recording of annotated video streams
- **Performance Monitoring**: Real-time FPS, inference time, and detection statistics
- **Flexible Camera Support**: USB cameras, IP cameras (RTSP), and embedded camera modules

## Quick Start

### Windows

```bash
# Using default settings
run_gem_e4_detector.bat

# Custom model and camera
run_gem_e4_detector.bat saved_models\multi_class_detector_best.pt 0 0.6
```

### Linux/Unix (GEM E4 onboard computer)

```bash
# Make script executable
chmod +x run_gem_e4_detector.sh

# Run with default settings
./run_gem_e4_detector.sh

# Custom configuration
./run_gem_e4_detector.sh saved_models/multi_class_detector_best.pt 0 0.6
```

### Python Direct

```bash
# Basic usage
python gem_e4_yolo_detector.py --model saved_models/multi_class_detector_best.pt

# Full options
python gem_e4_yolo_detector.py \
    --model saved_models/multi_class_detector_best.pt \
    --camera 0 \
    --conf 0.5 \
    --iou 0.4 \
    --img-size 640 \
    --save-video
```

## Command Line Options

| Option | Description | Default |
|--------|-------------|---------|
| `--model` | Path to YOLO model (.pt file) | `saved_models/multi_class_detector_best.pt` |
| `--camera` | Camera source (ID or RTSP URL) | `0` |
| `--conf` | Confidence threshold (0.0-1.0) | `0.5` |
| `--iou` | IoU threshold for NMS | `0.4` |
| `--img-size` | Input image size for inference | `640` |
| `--save-video` | Enable video recording | `False` |
| `--no-display` | Disable video display (headless mode) | `False` |
| `--no-logging` | Disable data logging | `False` |

## Camera Configuration

### USB Camera

```bash
# Default USB camera (usually camera 0)
python gem_e4_yolo_detector.py --camera 0

# Specific USB camera
python gem_e4_yolo_detector.py --camera 1
```

### IP Camera (RTSP)

```bash
# IP camera stream
python gem_e4_yolo_detector.py --camera "rtsp://192.168.1.100:554/stream"

# With authentication
python gem_e4_yolo_detector.py --camera "rtsp://username:password@192.168.1.100:554/stream"
```

### GEM E4 Specific Cameras

The GEM E4 typically uses:
- Front camera: Check your vehicle's camera setup
- Side cameras: May require RTSP streaming
- Rear camera: Verify camera ID or stream URL

## Performance Optimization

### For Real-Time Performance

1. **Reduce Input Size**: Use smaller image sizes for faster inference
   ```bash
   python gem_e4_yolo_detector.py --img-size 416
   ```

2. **Adjust Confidence Threshold**: Higher thresholds reduce false positives
   ```bash
   python gem_e4_yolo_detector.py --conf 0.6
   ```

3. **Use Optimized Models**: Consider YOLO11n or YOLOv8n for speed
   ```bash
   python gem_e4_yolo_detector.py --model yolo11s.pt
   ```

### For Embedded Systems (Jetson, Raspberry Pi)

```bash
# Lightweight configuration
python gem_e4_yolo_detector.py \
    --model yolo11s.pt \
    --img-size 416 \
    --conf 0.6 \
    --no-display
```

### GPU Acceleration

The script automatically uses GPU if available. Verify CUDA installation:

```python
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"CUDA device: {torch.cuda.get_device_name(0)}")
```

## Logging and Data Management

### Log Structure

All logs are saved in timestamped session directories:

```
gem_e4_logs/
└── session_20251111_143025/
    ├── detections.jsonl        # Detection results
    ├── performance.jsonl       # Performance metrics
    ├── events.txt              # System events
    ├── recording_20251111_143025.mp4  # Video (if enabled)
    └── frame_*.jpg             # Saved frames
```

### Detection Log Format (JSONL)

```json
{
  "timestamp": "2025-11-11T14:30:25.123456",
  "frame_id": 150,
  "detections": [
    {
      "bbox": [100, 200, 300, 400],
      "class_id": 0,
      "class_name": "person",
      "confidence": 0.85
    }
  ]
}
```

### Performance Log Format

```json
{
  "timestamp": "2025-11-11T14:30:25.123456",
  "frame_id": 150,
  "fps": 28.5,
  "inference_ms": 35.2,
  "avg_detections": 2.3,
  "total_frames": 150,
  "uptime_seconds": 5.26
}
```

## Keyboard Controls

While the detector is running:

| Key | Action |
|-----|--------|
| `q` | Quit the application |
| `s` | Save current frame to disk |
| `p` | Pause/Resume detection |
| `r` | Reset statistics |

## Integration with GEM E4 Systems

### ROS Integration (Optional)

If your GEM E4 uses ROS, you can modify the script to publish detections:

```python
# Add to imports
import rospy
from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2DArray

# In the processing loop
pub = rospy.Publisher('/yolo/detections', Detection2DArray, queue_size=10)
# Publish detections...
```

### CAN Bus Integration

For vehicle state integration, you may want to:
1. Subscribe to vehicle speed/status via CAN bus
2. Adjust detection parameters based on vehicle state
3. Trigger emergency stops based on critical detections

### GPS Integration

Log GPS coordinates with detections for mapping:

```python
# Add GPS data to detection logs
log_entry = {
    "timestamp": datetime.now().isoformat(),
    "gps": {"lat": lat, "lon": lon},
    "detections": detections
}
```

## Troubleshooting

### Camera Not Found

```
Error: Could not open camera 0
```

**Solutions:**
- Check camera connection: `ls /dev/video*` (Linux)
- Try different camera ID: `--camera 1`
- Verify USB permissions (Linux): Add user to `video` group
- Check camera drivers

### Low FPS / Slow Inference

**Solutions:**
- Reduce input size: `--img-size 416` or `--img-size 320`
- Use smaller model: YOLOv8n or YOLO11n
- Disable video display: `--no-display`
- Check GPU utilization
- Close other applications

### Out of Memory

**Solutions:**
- Reduce batch size (model setting)
- Use smaller input size
- Use FP16 precision (model export)
- Monitor system memory

### Connection Issues (IP Camera)

**Solutions:**
- Verify network connectivity: `ping <camera_ip>`
- Check RTSP URL format
- Verify authentication credentials
- Check firewall settings
- Reduce camera resolution/bitrate

## System Requirements

### Minimum Requirements
- Python 3.8+
- 4GB RAM
- USB 2.0 or network connectivity
- CPU: Intel i3 or equivalent

### Recommended Requirements
- Python 3.9+
- 8GB RAM
- USB 3.0
- GPU: NVIDIA GPU with CUDA support
- CPU: Intel i5 or better

### GEM E4 Typical Setup
- Embedded computer (Jetson Xavier, Jetson Orin, or x86 platform)
- Multiple cameras (USB/IP)
- GPS module
- CAN bus interface

## Model Selection

Available models in your workspace:

1. **multi_class_detector_best.pt** (Recommended)
   - Custom-trained on gesture recognition
   - Optimized for your specific use case
   - Path: `saved_models/multi_class_detector_best.pt`

2. **best.pt**
   - Alternative trained model
   - Path: `best.pt`

3. **yolo11s.pt**
   - Pre-trained YOLO11 small model
   - Good balance of speed and accuracy
   - Path: `yolo11s.pt`

## Safety Considerations

When deploying on an autonomous vehicle:

1. **Redundancy**: Use multiple cameras and sensors
2. **Failsafe**: Implement emergency stop mechanisms
3. **Testing**: Thoroughly test in controlled environments first
4. **Monitoring**: Monitor system health and performance
5. **Logging**: Keep comprehensive logs for analysis
6. **Validation**: Validate detections with other sensors

## Performance Benchmarks

Expected performance (approximate):

| Model | Input Size | FPS (GPU) | FPS (CPU) | Accuracy |
|-------|------------|-----------|-----------|----------|
| YOLOv8n | 640 | 100+ | 15-20 | Good |
| YOLOv8s | 640 | 80+ | 10-15 | Better |
| YOLOv8m | 640 | 50+ | 5-10 | Best |
| YOLO11s | 640 | 90+ | 12-18 | Better |

*Benchmarks vary based on hardware*

## Advanced Configuration

### Headless Operation (No Display)

For deployment without monitor:

```bash
python gem_e4_yolo_detector.py \
    --model saved_models/multi_class_detector_best.pt \
    --no-display \
    --save-video
```

### Systemd Service (Linux)

Create a systemd service for auto-start:

```ini
[Unit]
Description=GEM E4 YOLO Detector
After=network.target

[Service]
Type=simple
User=gem
WorkingDirectory=/path/to/ECE484_YoloV8
ExecStart=/usr/bin/python3 gem_e4_yolo_detector.py --no-display
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable gem-e4-detector
sudo systemctl start gem-e4-detector
```

## Support and Maintenance

### Viewing Logs

```bash
# View event log
tail -f gem_e4_logs/session_*/events.txt

# Parse detection logs
python -c "import json; [print(json.loads(line)) for line in open('gem_e4_logs/session_*/detections.jsonl')]"

# Analyze performance
python -c "import json, statistics; times = [json.loads(line)['inference_ms'] for line in open('gem_e4_logs/session_*/performance.jsonl')]; print(f'Avg: {statistics.mean(times):.2f}ms')"
```

### Updating the Model

To use a new trained model:

```bash
# Copy new model
cp /path/to/new_model.pt saved_models/

# Run with new model
python gem_e4_yolo_detector.py --model saved_models/new_model.pt
```

## Additional Resources

- YOLO Documentation: https://docs.ultralytics.com/
- OpenCV Documentation: https://docs.opencv.org/
- GEM E4 Documentation: Check your vehicle manual
- Python Documentation: https://docs.python.org/

## License and Credits

Built using:
- Ultralytics YOLO
- OpenCV
- PyTorch
- NumPy

## Contact

For issues and questions:
- Check the troubleshooting section
- Review logs in `gem_e4_logs/`
- Consult your system administrator

---

**Last Updated**: November 11, 2025
**Version**: 1.0

