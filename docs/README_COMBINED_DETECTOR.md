```markdown
# Multi-Class Object Detector: Peace Gestures + Traffic Objects

Train a YOLO model to detect **4 classes**:
1. **peace** - Peace hand gesture
2. **peace_inverted** - Inverted peace gesture  
3. **stop_sign** - Traffic stop signs
4. **traffic_cone** - Traffic/construction cones

## 🎯 Overview

This project provides a complete pipeline to:
- Download only required gesture data from HaGRID (peace gestures only, ~5-10GB vs 82GB full dataset)
- Download stop sign and traffic cone datasets
- Merge multiple datasets into unified YOLO format
- Fine-tune YOLO11 models with transfer learning
- Export for deployment

## 📋 Requirements

```bash
pip install -r requirements_peace_training.txt
```

**Key dependencies:**
- ultralytics >= 8.3.0
- torch >= 2.0.0
- opencv-python >= 4.8.0
- pyyaml >= 6.0

## 🚀 Quick Start

### Option 1: Automated Workflow (Linux/Mac)

```bash
chmod +x run_complete_workflow.sh
./run_complete_workflow.sh
```

### Option 2: Manual Step-by-Step

#### Step 1: Download Peace Gestures from HaGRID

```bash
python tools/download_hagrid_peace.py \
    --output_dir hagrid_peace \
    --gestures peace peace_inverted \
    --dataset_type subsample
```

**Size:** ~5-10GB (subsample) vs 82GB (full dataset)

#### Step 2: Convert HaGRID to YOLO Format

```bash
python tools/convert_hagrid_to_yolo.py \
    --hagrid_dir hagrid_peace \
    --output_dir yolo_peace_dataset \
    --gestures peace peace_inverted
```

#### Step 3: Download Traffic Datasets

```bash
python tools/download_traffic_datasets.py --output_dir traffic_data
```

This creates `traffic_data/DOWNLOAD_INSTRUCTIONS.md` with detailed instructions.

**Recommended sources:**

**A. Roboflow Universe (Easiest - Pre-formatted for YOLO)**

1. Go to https://universe.roboflow.com/
2. Search for "stop sign detection" → Download in YOLO format
3. Search for "traffic cone detection" → Download in YOLO format
4. Extract to separate directories

**B. COCO Dataset (Stop Signs)**

```bash
# Download COCO annotations
wget http://images.cocodataset.org/annotations/annotations_trainval2017.zip
unzip annotations_trainval2017.zip

# Download images (or use filtered subset)
wget http://images.cocodataset.org/zips/train2017.zip
wget http://images.cocodataset.org/zips/val2017.zip
```

**C. Open Images Dataset (Traffic Cones)**

```bash
pip install oidv4-toolkit
oidv4 downloader --classes "Traffic cone" --type_csv train --limit 2000
oidv4 downloader --classes "Stop sign" --type_csv train --limit 2000
```

#### Step 4: Merge All Datasets

```bash
python tools/merge_datasets.py \
    --hagrid yolo_peace_dataset \
    --stop_signs path/to/stop_signs_dataset \
    --traffic_cones path/to/traffic_cones_dataset \
    --output combined_dataset
```

This creates:
```
combined_dataset/
├── images/
│   ├── train/
│   ├── val/
│   └── test/
├── labels/
│   ├── train/
│   ├── val/
│   └── test/
└── dataset.yaml
```

#### Step 5: Train Multi-Class Detector

```bash
python train_combined_detector.py \
    --dataset combined_dataset/dataset.yaml \
    --model yolo11s.pt \
    --epochs 150 \
    --batch 16 \
    --device 0
```

**Training options:**

| Model | Parameters | Speed | Accuracy | Use Case |
|-------|-----------|-------|----------|----------|
| yolo11n.pt | 2.6M | Fastest | Good | Quick experiments, edge devices |
| yolo11s.pt | 9.4M | Fast | Better | **Recommended for most cases** |
| yolo11m.pt | 20.1M | Medium | High | Production, high accuracy needed |
| yolo11l.pt | 25.3M | Slow | Very High | Maximum accuracy |
| yolo11x.pt | 56.9M | Slowest | Best | Research, benchmarking |

#### Step 6: Validate Model

```bash
python train_combined_detector.py \
    --mode validate \
    --weights combined_detector_training/multi_class_detector/weights/best.pt \
    --dataset combined_dataset/dataset.yaml
```

#### Step 7: Test Inference

```bash
python train_combined_detector.py \
    --mode test \
    --weights combined_detector_training/multi_class_detector/weights/best.pt \
    --test_images test1.jpg test2.jpg test3.jpg \
    --conf 0.25
```

## 💻 Usage Examples

### Python Inference

```python
from ultralytics import YOLO

# Load trained model
model = YOLO('combined_detector_training/multi_class_detector/weights/best.pt')

# Predict on image
results = model('test_image.jpg')

# Process results
for result in results:
    boxes = result.boxes
    for box in boxes:
        cls = int(box.cls[0])
        conf = float(box.conf[0])
        xyxy = box.xyxy[0].tolist()
        
        class_names = ['peace', 'peace_inverted', 'stop_sign', 'traffic_cone']
        print(f'{class_names[cls]}: {conf:.2f} at {xyxy}')
```

### Real-time Webcam Detection

```python
from ultralytics import YOLO

model = YOLO('combined_detector_training/multi_class_detector/weights/best.pt')

# Run on webcam (source=0)
results = model.predict(source=0, show=True, conf=0.5)
```

### Video Processing

```python
from ultralytics import YOLO

model = YOLO('combined_detector_training/multi_class_detector/weights/best.pt')

# Process video file
results = model.predict(
    source='input_video.mp4',
    save=True,
    conf=0.5,
    project='video_results'
)
```

### Batch Processing

```python
from ultralytics import YOLO
from pathlib import Path

model = YOLO('combined_detector_training/multi_class_detector/weights/best.pt')

# Process all images in directory
image_dir = Path('test_images')
for img_path in image_dir.glob('*.jpg'):
    results = model.predict(source=str(img_path), save=True)
    print(f'Processed: {img_path.name}')
```

## 📊 Expected Performance

### Dataset Sizes (Approximate)

| Component | Subsample | Full |
|-----------|-----------|------|
| HaGRID Peace | ~5-10 GB | ~40 GB |
| Stop Signs (COCO) | ~2-3 GB | ~10 GB |
| Traffic Cones | ~1-2 GB | ~5 GB |
| **Total** | **~8-15 GB** | **~55 GB** |

### Training Time (RTX 3090)

| Model | Epochs | Time |
|-------|--------|------|
| yolo11n | 150 | ~3-4 hours |
| yolo11s | 150 | ~5-7 hours |
| yolo11m | 150 | ~8-12 hours |

### Expected Metrics

With proper training:
- **mAP50**: 0.85-0.92
- **mAP50-95**: 0.65-0.80
- **Inference Speed**: 5-20ms per image (GPU)

Per-class performance:
- Peace gestures: mAP50 ~0.90-0.95 (HaGRID is high quality)
- Stop signs: mAP50 ~0.85-0.92 (depends on dataset)
- Traffic cones: mAP50 ~0.80-0.88 (varies by lighting/conditions)

## 🛠️ Advanced Configuration

### Custom Augmentation

```python
python train_combined_detector.py \
    --dataset combined_dataset/dataset.yaml \
    --model yolo11s.pt \
    --epochs 200 \
    --batch 16 \
    --imgsz 1280 \
    --hsv_h 0.02 \
    --hsv_s 0.8 \
    --hsv_v 0.5 \
    --degrees 10 \
    --translate 0.2 \
    --scale 0.7 \
    --fliplr 0.5
```

### Multi-GPU Training

```bash
# Use multiple GPUs
python train_combined_detector.py \
    --device 0,1,2,3 \
    --batch 64
```

### Resume Training

```bash
python train_combined_detector.py \
    --resume combined_detector_training/multi_class_detector/weights/last.pt
```

### Export to Different Formats

```python
from ultralytics import YOLO

model = YOLO('combined_detector_training/multi_class_detector/weights/best.pt')

# Export to ONNX
model.export(format='onnx', imgsz=640)

# Export to TensorRT
model.export(format='engine', imgsz=640)

# Export to TFLite
model.export(format='tflite', imgsz=640)

# Export to CoreML (for iOS)
model.export(format='coreml', imgsz=640)
```

## 📁 Project Structure

```
.
├── download_hagrid_peace.py          # Download HaGRID subset
├── convert_hagrid_to_yolo.py         # Convert to YOLO format
├── download_traffic_datasets.py      # Traffic dataset downloader
├── merge_datasets.py                 # Merge multiple datasets
├── train_combined_detector.py        # Train multi-class model
├── train_yolo_peace.py              # Single-class training (peace only)
├── run_complete_workflow.sh          # Automated workflow
├── requirements_peace_training.txt   # Python dependencies
├── README_COMBINED_DETECTOR.md       # This file
│
├── hagrid_peace/                     # Downloaded HaGRID data
├── yolo_peace_dataset/               # YOLO format peace gestures
├── traffic_data/                     # Traffic datasets
│   ├── stop_signs/
│   └── traffic_cones/
├── combined_dataset/                 # Merged dataset
│   ├── images/
│   ├── labels/
│   └── dataset.yaml
│
└── combined_detector_training/       # Training results
    └── multi_class_detector/
        ├── weights/
        │   ├── best.pt
        │   └── last.pt
        ├── results.png
        └── confusion_matrix.png
```

## 🐛 Troubleshooting

### Out of Memory

```bash
# Reduce batch size
python train_combined_detector.py --batch 8

# Use smaller model
python train_combined_detector.py --model yolo11n.pt --batch 8

# Reduce image size
python train_combined_detector.py --imgsz 416
```

### Slow Training

```bash
# Enable image caching (uses more RAM but faster)
python train_combined_detector.py --cache ram

# Use mixed precision training (default: enabled)
python train_combined_detector.py --amp True

# Reduce workers if I/O bottleneck
python train_combined_detector.py --workers 4
```

### Poor Performance on Specific Class

Check class balance:
```python
# In merge_datasets.py output, check class distribution
# If imbalanced, consider:
# 1. Collecting more data for underrepresented class
# 2. Adjusting class weights
# 3. Using data augmentation
```

### Dataset Not Found

```bash
# Verify dataset structure
python -c "
from pathlib import Path
import yaml

with open('combined_dataset/dataset.yaml') as f:
    config = yaml.safe_load(f)
    
print('Dataset path:', config['path'])
print('Train:', Path(config['path']) / config['train'])
print('Val:', Path(config['path']) / config['val'])
"
```

## 🎓 Training Tips

1. **Start with subsample datasets** for quick iteration
2. **Monitor training with TensorBoard**:
   ```bash
   tensorboard --logdir combined_detector_training
   ```
3. **Use early stopping** (default: 50 epochs patience)
4. **Validate on diverse test images** from different sources
5. **Fine-tune hyperparameters** based on validation metrics
6. **Use data augmentation** for better generalization
7. **Consider class imbalance** - ensure balanced representation

## 📚 References

- **HaGRID Dataset**: https://github.com/hukenovs/hagrid
  - Paper: [HaGRIDv2: 1M Images for Static and Dynamic Hand Gesture Recognition](https://arxiv.org/abs/2412.01508)
- **Ultralytics YOLO**: https://github.com/ultralytics/ultralytics
  - Docs: https://docs.ultralytics.com
- **COCO Dataset**: https://cocodataset.org/
- **Open Images Dataset**: https://storage.googleapis.com/openimages/web/index.html
- **Roboflow Universe**: https://universe.roboflow.com/

## 📄 Citation

If you use this code or datasets, please cite:

```bibtex
@misc{nuzhdin2024hagridv21mimagesstatic,
    title={HaGRIDv2: 1M Images for Static and Dynamic Hand Gesture Recognition}, 
    author={Anton Nuzhdin and Alexander Nagaev and Alexander Sautin and Alexander Kapitanov and Karina Kvanchiani},
    year={2024},
    eprint={2412.01508},
    archivePrefix={arXiv},
    primaryClass={cs.CV},
    url={https://arxiv.org/abs/2412.01508}, 
}

@software{yolo11_ultralytics,
  author = {Glenn Jocher and Jing Qiu},
  title = {Ultralytics YOLO11},
  version = {11.0.0},
  year = {2024},
  url = {https://github.com/ultralytics/ultralytics},
}
```

## 📝 License

- **Training Code**: MIT License (this repository)
- **HaGRID Dataset**: Creative Commons Attribution-ShareAlike 4.0
- **Ultralytics YOLO**: AGPL-3.0 or Enterprise License
- **COCO Dataset**: Creative Commons Attribution 4.0

## 🤝 Contributing

Contributions welcome! Areas for improvement:
- Additional traffic object classes
- More efficient dataset downloading
- Hyperparameter optimization
- Deployment examples (mobile, edge devices)
- Performance benchmarks

## 💬 Support

For issues:
1. Check troubleshooting section above
2. Review [Ultralytics docs](https://docs.ultralytics.com)
3. Check [HaGRID repository](https://github.com/hukenovs/hagrid)
4. Open an issue with details about your setup

## 🎯 Next Steps

After training your model:

1. **Evaluate on diverse test sets**
2. **Export for your target platform** (ONNX, TensorRT, TFLite, etc.)
3. **Integrate into your application**
4. **Monitor performance in production**
5. **Collect edge cases for retraining**

Happy detecting! 🚀
```



