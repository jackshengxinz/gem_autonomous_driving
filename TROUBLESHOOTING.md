# Troubleshooting Guide 🔧

Common issues and solutions for YOLO camera testing.

## OpenMP Duplicate Library Error

### Error Message:
```
OMP: Error #15: Initializing libiomp5md.dll, but found libiomp5md.dll already initialized.
```

### ✅ Solution - Already Fixed!

I've already added the fix to all scripts. The scripts now automatically set `KMP_DUPLICATE_LIB_OK=TRUE` before importing libraries.

**What was done:**
- Added `os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'` to both Python scripts
- Added environment variable to batch and shell scripts

**You can now run:**
```bash
python quick_camera_test.py
```

The error should be gone!

### Alternative Manual Fix

If you still see the error, you can set it manually:

**Windows (PowerShell):**
```powershell
$env:KMP_DUPLICATE_LIB_OK="TRUE"
python quick_camera_test.py
```

**Windows (Command Prompt):**
```cmd
set KMP_DUPLICATE_LIB_OK=TRUE
python quick_camera_test.py
```

**Linux/Mac:**
```bash
export KMP_DUPLICATE_LIB_OK=TRUE
python quick_camera_test.py
```

### Permanent Fix (Optional)

To set this permanently on Windows:

1. Search for "Environment Variables" in Windows
2. Click "Edit the system environment variables"
3. Click "Environment Variables" button
4. Under "User variables", click "New"
5. Variable name: `KMP_DUPLICATE_LIB_OK`
6. Variable value: `TRUE`
7. Click OK

---

## Camera Issues

### Camera Won't Open

**Error:**
```
Error: Could not open camera 0
```

**Solutions:**

1. **Try different camera IDs:**
   ```bash
   python real_time_performance_test.py --model best.pt --camera 0
   python real_time_performance_test.py --model best.pt --camera 1
   python real_time_performance_test.py --model best.pt --camera 2
   ```

2. **Check if camera is in use:**
   - Close other applications using the camera (Zoom, Teams, etc.)
   - Restart your computer

3. **Check camera permissions:**
   - Windows Settings → Privacy → Camera
   - Allow desktop apps to access camera

4. **Test camera with Windows Camera app:**
   - Open Windows Camera app
   - Verify camera works

### Camera Opens But Shows Black Screen

**Solutions:**

1. **Check camera privacy settings**
2. **Update camera drivers:**
   - Device Manager → Cameras → Right-click → Update driver
3. **Try external webcam** if using laptop camera

---

## Performance Issues

### Low FPS / Slow Performance

**Current FPS < 15:**

**Solutions:**

1. **Use smaller image size:**
   ```bash
   python real_time_performance_test.py --model best.pt --img-size 320
   ```

2. **Increase confidence threshold:**
   ```bash
   python real_time_performance_test.py --model best.pt --conf 0.5
   ```

3. **Hide labels:**
   ```bash
   python real_time_performance_test.py --model best.pt --no-labels
   ```

4. **Check GPU usage:**
   ```bash
   nvidia-smi
   ```
   If no GPU detected, PyTorch will use CPU (slower)

5. **Close other applications:**
   - Close browsers, games, video editors
   - Close other Python processes

6. **Check CPU usage:**
   - Task Manager → Performance
   - Make sure CPU isn't at 100%

### CUDA Out of Memory

**Error:**
```
RuntimeError: CUDA out of memory
```

**Solutions:**

1. **Use smaller image size:**
   ```bash
   python real_time_performance_test.py --model best.pt --img-size 416
   ```

2. **Close other GPU applications**

3. **Restart Python and try again**

---

## Detection Issues

### No Detections Showing

**Solutions:**

1. **Lower confidence threshold:**
   ```bash
   python real_time_performance_test.py --model best.pt --conf 0.15
   ```

2. **Check lighting:**
   - Ensure good illumination
   - Avoid backlighting
   - Use natural or bright artificial light

3. **Verify model classes:**
   ```bash
   python check_requirements.py
   ```
   Make sure objects you're showing match the training classes

4. **Test with sample images first:**
   ```bash
   python scripts/run_inference.py --model best.pt --source test_image.jpg
   ```

5. **Check distance:**
   - Move closer or farther from camera
   - Try different angles

### Too Many False Detections

**Solutions:**

1. **Increase confidence threshold:**
   ```bash
   python real_time_performance_test.py --model best.pt --conf 0.5
   ```

2. **Adjust IoU threshold:**
   ```bash
   python real_time_performance_test.py --model best.pt --iou 0.6
   ```

---

## Import/Installation Issues

### ModuleNotFoundError: No module named 'cv2'

**Solution:**
```bash
pip install opencv-python
```

### ModuleNotFoundError: No module named 'ultralytics'

**Solution:**
```bash
pip install ultralytics
```

### ImportError: DLL load failed

**This is often the OpenMP issue mentioned above.**

**Solutions:**

1. **Already fixed in scripts** - just run them
2. **Reinstall packages:**
   ```bash
   pip uninstall opencv-python opencv-contrib-python
   pip install opencv-python
   ```

3. **Check Python version:**
   ```bash
   python --version
   ```
   Should be Python 3.8 or higher

### Package conflicts

**Solution:**
```bash
# Create a fresh virtual environment
python -m venv yolo_env
# Activate it
yolo_env\Scripts\activate  # Windows
source yolo_env/bin/activate  # Linux/Mac
# Install packages
pip install ultralytics opencv-python numpy
```

---

## Video Recording Issues

### Video Won't Save

**Solutions:**

1. **Check disk space**

2. **Verify output path:**
   ```bash
   python real_time_performance_test.py --model best.pt --save-video --output C:\Users\YourName\Desktop\output.mp4
   ```

3. **Try different codec:**
   Edit `real_time_performance_test.py`, line ~322:
   ```python
   fourcc = cv2.VideoWriter_fourcc(*'XVID')  # Try XVID instead of mp4v
   ```

4. **Install ffmpeg:**
   ```bash
   pip install ffmpeg-python
   ```

### Video Quality Poor

**Solutions:**

1. **Use larger image size:**
   ```bash
   python real_time_performance_test.py --model best.pt --img-size 1280 --save-video
   ```

2. **Adjust video writer FPS:**
   Edit script, increase FPS value from 20.0 to 30.0

---

## Windows-Specific Issues

### PowerShell Execution Policy Error

**Error:**
```
cannot be loaded because running scripts is disabled on this system
```

**Solution:**
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### Path Issues

**Use forward slashes or raw strings:**
```python
MODEL_PATH = r"C:\Users\Name\model.pt"
# or
MODEL_PATH = "C:/Users/Name/model.pt"
```

---

## Display Issues

### Window Too Small/Large

**Solution:**

1. **Resize window manually** (drag corners)

2. **Edit script to set window size:**
   Add after `cv2.imshow()`:
   ```python
   cv2.namedWindow('YOLO Performance Test', cv2.WINDOW_NORMAL)
   cv2.resizeWindow('YOLO Performance Test', 1280, 720)
   ```

### Can't See Overlay Text

**Solutions:**

1. **Adjust overlay transparency:** 
   Edit `real_time_performance_test.py`, line ~92:
   ```python
   cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)  # Increase first number
   ```

2. **Change text color:**
   Line ~109, change `(0, 255, 0)` to `(255, 255, 255)` for white text

---

## Model Loading Issues

### Model Not Found

**Error:**
```
Error: Model not found at best.pt
```

**Solutions:**

1. **Check file exists:**
   ```bash
   dir best.pt  # Windows
   ls best.pt   # Linux/Mac
   ```

2. **Use full path:**
   ```bash
   python real_time_performance_test.py --model "C:\Users\13652\OneDrive\桌面\ECE484_yolo\ECE484_YoloV8\best.pt"
   ```

3. **Verify model format:**
   - Must be `.pt` file
   - Should be YOLOv8 format

### Model Loads But Errors on Inference

**Solutions:**

1. **Check model compatibility:**
   ```bash
   python -c "from ultralytics import YOLO; model = YOLO('best.pt'); print(model.names)"
   ```

2. **Re-export model:**
   ```python
   from ultralytics import YOLO
   model = YOLO('best.pt')
   model.export(format='torchscript')
   ```

---

## Keyboard Issues

### 'q' Key Not Working

**Solutions:**

1. **Make sure video window is focused** (click on it)
2. **Try Escape key** as alternative
3. **Use Ctrl+C** in terminal to force quit
4. **Close window with X button**

---

## Testing Tips

### Verify Everything Works

1. **Check requirements:**
   ```bash
   python check_requirements.py
   ```

2. **Test with image first:**
   ```bash
   python scripts/run_inference.py --model best.pt --source test_image.jpg
   ```

3. **Then test camera:**
   ```bash
   python quick_camera_test.py
   ```

### Benchmark Performance

```bash
# Test at different sizes
for size in 320 416 640 1280
do
    python real_time_performance_test.py --model best.pt --img-size $size
done
```

---

## Still Having Issues?

### Debug Steps

1. **Run with verbose output:**
   Edit scripts, change `verbose=False` to `verbose=True`

2. **Check Python environment:**
   ```bash
   python --version
   pip list
   ```

3. **Test components separately:**
   ```python
   # Test camera
   import cv2
   cap = cv2.VideoCapture(0)
   print(cap.isOpened())
   
   # Test model
   from ultralytics import YOLO
   model = YOLO('best.pt')
   print(model.names)
   ```

4. **Check for updates:**
   ```bash
   pip install --upgrade ultralytics opencv-python
   ```

### Get Help

- Ultralytics Docs: https://docs.ultralytics.com
- OpenCV Docs: https://docs.opencv.org
- PyTorch Docs: https://pytorch.org/docs

---

## Quick Reference

| Issue | Quick Fix |
|-------|-----------|
| OpenMP Error | Already fixed in scripts! |
| Camera won't open | Try `--camera 1` |
| Low FPS | Use `--img-size 320` |
| No detections | Use `--conf 0.15` |
| Import error | `pip install ultralytics opencv-python` |
| CUDA error | Use `--img-size 416` |

---

**Most issues are resolved by:**
1. Using the fixed scripts (OpenMP fix included)
2. Adjusting confidence threshold
3. Changing image size
4. Trying different camera ID

Happy troubleshooting! 🚀





