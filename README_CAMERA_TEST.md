# YOLO Real-Time Camera Testing 🎥

Test your YOLO model's real-time performance with your webcam!

## 🚀 Quick Start (3 Steps)

### Step 1: Check Requirements
```bash
python check_requirements.py
```

If any packages are missing:
```bash
pip install ultralytics opencv-python numpy torch
```

**Note:** The scripts include an automatic fix for the OpenMP duplicate library warning. You can safely ignore any initial warnings.

### Step 2: Run the Test

**Option A - Simple Test (Easiest):**
```bash
python quick_camera_test.py
```

**Option B - Double-click to run:**
- Windows: Double-click `run_camera_test.bat`
- Linux/Mac: Run `./run_camera_test.sh` (after `chmod +x run_camera_test.sh`)

**Option C - Advanced Performance Test:**
```bash
python real_time_performance_test.py --model best.pt
```

### Step 3: View Results
- A window will open showing your camera feed with detections
- Press **'q'** to quit

## 📁 Files Created

| File | Description |
|------|-------------|
| `quick_camera_test.py` | Simple camera test with FPS counter |
| `real_time_performance_test.py` | Advanced test with detailed metrics |
| `check_requirements.py` | Verify all packages are installed |
| `run_camera_test.bat` | Windows batch file (double-click to run) |
| `run_camera_test.sh` | Linux/Mac shell script |
| `CAMERA_TESTING_GUIDE.md` | Comprehensive guide with all options |

## 📊 What You'll See

### Simple Test (quick_camera_test.py)
- Live camera feed
- Bounding boxes around detected objects
- Real-time FPS counter

### Advanced Test (real_time_performance_test.py)
- All features from simple test, plus:
- Current FPS and Overall FPS
- Average inference time (ms)
- Detection counts per class
- Total frames processed
- Performance statistics overlay

## ⌨️ Keyboard Controls

| Key | Action |
|-----|--------|
| **q** | Quit the application |
| **s** | Save current frame (advanced test only) |
| **p** | Pause/resume (advanced test only) |

## 🎯 Common Use Cases

### 1. Quick FPS Test
```bash
python quick_camera_test.py
```

### 2. Detailed Performance Analysis
```bash
python real_time_performance_test.py --model best.pt
```

### 3. Test with Different Confidence Levels
```bash
# More detections (lower confidence)
python real_time_performance_test.py --model best.pt --conf 0.15

# Fewer detections (higher confidence)
python real_time_performance_test.py --model best.pt --conf 0.5
```

### 4. Optimize for Speed
```bash
python real_time_performance_test.py --model best.pt --img-size 320 --no-labels
```

### 5. Optimize for Accuracy
```bash
python real_time_performance_test.py --model best.pt --img-size 1280 --conf 0.15
```

### 6. Record Performance Video
```bash
python real_time_performance_test.py --model best.pt --save-video --output my_test.mp4
```

## 🔧 Configuration Options

### `real_time_performance_test.py` Arguments:

```bash
--model       Path to your YOLO model (.pt file) [Required]
--camera      Camera ID (0=default, 1, 2, etc.)
--conf        Confidence threshold (0-1, default: 0.25)
--iou         IoU threshold for NMS (0-1, default: 0.45)
--img-size    Input size for inference (default: 640)
              Options: 320 (fast), 416, 640, 1280 (accurate)
--no-labels   Hide labels for faster rendering
--save-video  Save output video
--output      Output video filename
```

### `quick_camera_test.py` Configuration:

Edit the file to change these constants:
```python
MODEL_PATH = "best.pt"           # Your model path
CAMERA_ID = 0                    # Camera device ID
CONFIDENCE_THRESHOLD = 0.25      # Detection confidence
```

## 📈 Understanding Performance

### FPS (Frames Per Second)
- **30+ FPS**: Excellent (smooth real-time)
- **15-30 FPS**: Good (usable for most applications)
- **<15 FPS**: Slow (may need optimization)

### Inference Time
- **<20 ms**: Excellent (50+ FPS possible)
- **20-40 ms**: Good (25-50 FPS)
- **40-100 ms**: Acceptable (10-25 FPS)
- **>100 ms**: Slow (<10 FPS)

### Tips to Improve FPS:
1. ✅ Use smaller image size: `--img-size 416` or `320`
2. ✅ Increase confidence threshold: `--conf 0.5`
3. ✅ Hide labels: `--no-labels`
4. ✅ Use GPU (check with `nvidia-smi`)
5. ✅ Close other applications
6. ✅ Use lower camera resolution

## ❓ Troubleshooting

### Camera Won't Open
```bash
# Try different camera IDs
python real_time_performance_test.py --model best.pt --camera 1
python real_time_performance_test.py --model best.pt --camera 2
```

### No Detections
- Lower confidence: `--conf 0.15`
- Check lighting (ensure good illumination)
- Test with sample images first
- Verify model classes match your objects

### Slow Performance
- Reduce image size: `--img-size 416`
- Check if GPU is being used: Run `nvidia-smi`
- Use `--no-labels` flag
- Close other applications

### Import Errors
```bash
# Install all required packages
pip install ultralytics opencv-python numpy torch

# Or check what's missing
python check_requirements.py
```

### ModuleNotFoundError: No module named 'cv2'
```bash
pip install opencv-python
```

### CUDA Out of Memory
- Reduce image size: `--img-size 320`
- Close other GPU applications
- Reduce batch size (camera uses batch size 1 by default)

## 💡 Examples

### Example 1: First Time Testing
```bash
# Check everything is installed
python check_requirements.py

# Run simple test
python quick_camera_test.py
```

### Example 2: Performance Benchmarking
```bash
# Test at different image sizes
python real_time_performance_test.py --model best.pt --img-size 320
python real_time_performance_test.py --model best.pt --img-size 640
python real_time_performance_test.py --model best.pt --img-size 1280
```

### Example 3: Record Demo Video
```bash
python real_time_performance_test.py \
    --model best.pt \
    --conf 0.3 \
    --save-video \
    --output demo_video.mp4
```

### Example 4: Multiple Cameras
```bash
# Test all available cameras
python real_time_performance_test.py --model best.pt --camera 0
python real_time_performance_test.py --model best.pt --camera 1
python real_time_performance_test.py --model best.pt --camera 2
```

## 📚 Additional Resources

- **Detailed Guide**: See `CAMERA_TESTING_GUIDE.md` for comprehensive documentation
- **Ultralytics Docs**: https://docs.ultralytics.com
- **OpenCV Docs**: https://docs.opencv.org

## 🎓 Model Information

Your model (`best.pt`) was trained with YOLOv8. The scripts automatically:
- Load class names from the model
- Generate unique colors for each class
- Display confidence scores
- Track performance metrics

## 🔄 Next Steps

After testing:
1. ✅ Note your FPS and inference time
2. ✅ Test in different lighting conditions
3. ✅ Test at different distances
4. ✅ Record videos for analysis
5. ✅ Compare with different confidence thresholds
6. ✅ Optimize based on your needs (speed vs accuracy)

## 📝 Notes

- The scripts work with any YOLOv8 model (.pt file)
- GPU acceleration is automatic if CUDA is available
- Camera permissions may be required (check OS settings)
- Results may vary based on hardware and lighting

---

**Happy Testing! 🚀**

For questions or issues, refer to `CAMERA_TESTING_GUIDE.md` or check the Ultralytics documentation.

