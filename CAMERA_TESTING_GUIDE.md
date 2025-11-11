# Real-Time Camera Performance Testing Guide

This guide explains how to test your YOLO model's real-time performance using your webcam.

## Quick Start (Easiest Method)

The simplest way to test your model:

```bash
python quick_camera_test.py
```

This will:
- Load your `best.pt` model
- Open your default camera (ID: 0)
- Display detections with FPS counter
- Press 'q' to quit

## Advanced Performance Testing

For detailed performance metrics and analysis:

```bash
python real_time_performance_test.py --model best.pt
```

### Features

The advanced script provides:
- **Real-time FPS monitoring** (current and overall)
- **Inference time tracking** (average in milliseconds)
- **Detection statistics** (per-class counts, averages)
- **Performance overlay** (semi-transparent info panel)
- **Video recording** (optional)
- **Frame capture** (press 's' to save frames)
- **Pause/resume** (press 'p')

### Command-Line Options

```bash
python real_time_performance_test.py \
    --model best.pt \
    --camera 0 \
    --conf 0.25 \
    --iou 0.45 \
    --img-size 640 \
    --save-video \
    --output performance_output.mp4
```

#### Arguments:

- `--model`: Path to your YOLO model (.pt file) [**Required**]
- `--camera`: Camera device ID (default: 0)
  - 0 = default webcam
  - 1, 2, etc. = other connected cameras
- `--conf`: Confidence threshold 0-1 (default: 0.25)
  - Lower = more detections (but more false positives)
  - Higher = fewer detections (but more accurate)
- `--iou`: IoU threshold for NMS (default: 0.45)
- `--img-size`: Input image size for inference (default: 640)
  - Smaller = faster but less accurate (e.g., 320, 416)
  - Larger = slower but more accurate (e.g., 1280)
- `--no-labels`: Hide bounding box labels (faster rendering)
- `--save-video`: Save output video with detections
- `--output`: Output video filename (default: performance_test_output.mp4)

### Keyboard Controls

During execution:
- **'q'**: Quit the application
- **'s'**: Save current frame as image
- **'p'**: Pause/resume processing

## Using the Existing Webcam Script

You can also use the existing inference script:

```bash
python scripts/run_inference.py --model best.pt --webcam --conf 0.25
```

## Examples

### Example 1: Basic Test
```bash
python quick_camera_test.py
```

### Example 2: Performance Analysis
```bash
python real_time_performance_test.py --model best.pt --camera 0
```

### Example 3: High-Speed Testing (Smaller Image Size)
```bash
python real_time_performance_test.py --model best.pt --img-size 416
```

### Example 4: Save Performance Video
```bash
python real_time_performance_test.py \
    --model best.pt \
    --save-video \
    --output my_test_results.mp4
```

### Example 5: Multiple Cameras
```bash
# Test with second camera
python real_time_performance_test.py --model best.pt --camera 1
```

### Example 6: Optimize for Speed
```bash
python real_time_performance_test.py \
    --model best.pt \
    --img-size 320 \
    --no-labels \
    --conf 0.5
```

## Performance Tips

### To Maximize FPS:

1. **Reduce input size**: Use `--img-size 416` or `--img-size 320`
2. **Increase confidence**: Use `--conf 0.5` to reduce detections
3. **Hide labels**: Use `--no-labels` flag
4. **Use GPU**: Ensure CUDA is available (check with `nvidia-smi`)

### To Maximize Accuracy:

1. **Increase input size**: Use `--img-size 1280`
2. **Lower confidence**: Use `--conf 0.15`
3. **Adjust IoU**: Use `--iou 0.3` for crowded scenes

## Understanding the Metrics

### FPS (Frames Per Second)
- **Current FPS**: Real-time FPS over last 30 frames
- **Overall FPS**: Average FPS since start
- **Good**: 30+ FPS (smooth real-time)
- **Acceptable**: 15-30 FPS
- **Slow**: <15 FPS

### Inference Time
- Time for model to process one frame (in milliseconds)
- **Excellent**: <20 ms (50+ FPS possible)
- **Good**: 20-40 ms (25-50 FPS)
- **Acceptable**: 40-100 ms (10-25 FPS)
- **Slow**: >100 ms (<10 FPS)

### Detection Statistics
- Shows number of objects detected per class
- Averages over last 30 frames
- Helps understand model behavior

## Troubleshooting

### Camera Not Opening
```python
# Try different camera IDs
python real_time_performance_test.py --model best.pt --camera 1
python real_time_performance_test.py --model best.pt --camera 2
```

### Low FPS
1. Check GPU availability: Run `nvidia-smi` in terminal
2. Reduce image size: Add `--img-size 416`
3. Close other applications
4. Check camera resolution (lower is faster)

### No Detections
1. Lower confidence: `--conf 0.15`
2. Check if model classes match your objects
3. Ensure good lighting
4. Test with sample images first

### Import Errors
```bash
# Install required packages
pip install ultralytics opencv-python numpy
```

## System Requirements

### Minimum:
- Python 3.8+
- OpenCV (opencv-python)
- Ultralytics YOLO
- NumPy
- Webcam

### Recommended:
- NVIDIA GPU with CUDA support
- 8GB+ RAM
- Good lighting for camera
- USB 3.0 camera (for higher FPS)

## Output

### Console Output
```
============================================================
YOLO Real-Time Performance Test
============================================================
Loading model: best.pt
Model loaded successfully!
Classes: ['peace', 'palm', 'fist']
Confidence threshold: 0.25
IoU threshold: 0.45
Image size: 640

Opening camera (ID: 0)...
Camera resolution: 1920x1080
Camera FPS: 30
============================================================
Starting real-time inference...
Press 'q' to quit
Press 's' to save current frame
Press 'p' to pause/resume
============================================================
```

### On-Screen Overlay
- FPS (Current)
- FPS (Overall)
- Inference Time
- Total Frames
- Average Detections
- Per-class detection counts

### Final Summary
```
============================================================
PERFORMANCE SUMMARY
============================================================
Total frames processed: 450
Overall FPS: 28.34
Average inference time: 32.45 ms
Average detections per frame: 1.2
Total runtime: 15.89 seconds
============================================================
```

## Advanced Usage

### Custom Camera Resolution
```python
# Edit quick_camera_test.py or real_time_performance_test.py
cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
```

### Batch Processing
```bash
# Test multiple configurations
for size in 320 416 640; do
    python real_time_performance_test.py \
        --model best.pt \
        --img-size $size \
        --save-video \
        --output results_${size}.mp4
done
```

## Next Steps

1. Test with different lighting conditions
2. Measure performance at different distances
3. Test with multiple objects
4. Record videos for analysis
5. Compare different model versions
6. Optimize based on your use case (speed vs accuracy)

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review Ultralytics documentation: https://docs.ultralytics.com
3. Check your model training metrics
4. Verify camera drivers and permissions


