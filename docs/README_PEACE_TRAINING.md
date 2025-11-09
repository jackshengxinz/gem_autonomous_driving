# YOLO Peace Gesture Detection Training

Fine-tune YOLO models on `peace` and `peace_inverted` gestures from the HaGRID dataset.

## Overview

This project provides scripts to:
1. Download only the `peace` and `peace_inverted` gesture data from HaGRID (reducing from 82GB to manageable size)
2. Convert HaGRID annotations to YOLO format
3. Fine-tune YOLO11 models on the gesture dataset
4. Export trained models for deployment

## Features

- **Selective Dataset Download**: Only download required gesture classes
- **Efficient Data Pipeline**: Convert HaGRID format to YOLO format
- **Transfer Learning**: Fine-tune from YOLO11 pretrained weights
- **Multiple Model Sizes**: Support for nano, small, medium, large, and xlarge variants
- **Easy Export**: Export to ONNX, TensorRT, TFLite, and more

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements_peace_training.txt
```

### 2. Verify Installation

```bash
python -c "from ultralytics import YOLO; print('Ultralytics installed successfully')"
```

## Quick Start

### Step 1: Download Dataset

Download only `peace` and `peace_inverted` gestures from HaGRID:

```bash
python tools/download_hagrid_peace.py \
    --output_dir hagrid_peace \
    --gestures peace peace_inverted \
    --dataset_type subsample
```

**Options:**
- `--output_dir`: Where to save downloaded data (default: `hagrid_peace`)
- `--gestures`: List of gestures to download (default: `peace peace_inverted`)
- `--dataset_type`: Use `subsample` (170k images) or `full` (550k images)

**Expected Size:** ~5-10GB for subsample vs 82GB for full dataset

### Step 2: Convert to YOLO Format

Convert HaGRID annotations to YOLO format:

```bash
python tools/convert_hagrid_to_yolo.py \
    --hagrid_dir hagrid_peace \
    --output_dir yolo_peace_dataset \
    --gestures peace peace_inverted
```

This creates:
```
yolo_peace_dataset/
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

### Step 3: Train YOLO Model

Fine-tune YOLO11 on peace gestures:

```bash
python tools/train_yolo_peace.py \
    --dataset yolo_peace_dataset/dataset.yaml \
    --model yolo11n.pt \
    --epochs 100 \
    --batch 16 \
    --imgsz 640 \
    --device 0
```

**Training Arguments:**
- `--model`: Model variant (`yolo11n.pt`, `yolo11s.pt`, `yolo11m.pt`, `yolo11l.pt`, `yolo11x.pt`)
- `--epochs`: Number of training epochs (default: 100)
- `--batch`: Batch size (default: 16)
- `--imgsz`: Input image size (default: 640)
- `--device`: Device (`0` for GPU, `cpu` for CPU)
- `--project`: Project name for saving results
- `--name`: Experiment name

**Model Size Comparison:**

| Model | Parameters | Speed (ms) | mAP50 |
|-------|-----------|------------|-------|
| yolo11n | 2.6M | 80 | Fast convergence |
| yolo11s | 9.4M | 130 | Better accuracy |
| yolo11m | 20.1M | 290 | High accuracy |
| yolo11l | 25.3M | 390 | Very high accuracy |
| yolo11x | 56.9M | 640 | Best accuracy |

**Recommendation:** Start with `yolo11n.pt` for quick experiments, use `yolo11s.pt` or `yolo11m.pt` for production.

### Step 4: Validate Model

Validate trained model on test set:

```bash
python tools/train_yolo_peace.py \
    --mode validate \
    --weights yolo_peace_training/peace_detector/weights/best.pt \
    --dataset yolo_peace_dataset/dataset.yaml
```

### Step 5: Export Model

Export for deployment:

```bash
python tools/train_yolo_peace.py \
    --mode export \
    --weights yolo_peace_training/peace_detector/weights/best.pt \
    --export_format onnx
```

**Supported formats:** `onnx`, `torchscript`, `tflite`, `saved_model`, `pb`, `tflite`, `edgetpu`, `tfjs`, `paddle`, `ncnn`

## Usage Examples

### Basic Training (Fastest)

```bash
# Quick training with nano model
python tools/train_yolo_peace.py --model yolo11n.pt --epochs 50 --batch 32
```

### High Accuracy Training

```bash
# Use medium model with more epochs
python tools/train_yolo_peace.py --model yolo11m.pt --epochs 200 --batch 16
```

### CPU Training

```bash
# Train on CPU (slower but no GPU required)
python tools/train_yolo_peace.py --device cpu --batch 8 --epochs 50
```

### Multi-GPU Training

```bash
# Use multiple GPUs
python tools/train_yolo_peace.py --device 0,1,2,3 --batch 64
```

## Inference

After training, use your model for inference:

```python
from ultralytics import YOLO

# Load trained model
model = YOLO('yolo_peace_training/peace_detector/weights/best.pt')

# Run inference
results = model('path/to/image.jpg')

# Process results
for result in results:
    boxes = result.boxes  # Bounding boxes
    for box in boxes:
        cls = int(box.cls[0])  # Class ID (0: peace, 1: peace_inverted)
        conf = float(box.conf[0])  # Confidence
        xyxy = box.xyxy[0].tolist()  # Bounding box coordinates
        
        gesture = 'peace' if cls == 0 else 'peace_inverted'
        print(f'{gesture}: {conf:.2f} at {xyxy}')
```

### Real-time Webcam Detection

```python
from ultralytics import YOLO

model = YOLO('yolo_peace_training/peace_detector/weights/best.pt')

# Run on webcam
results = model.predict(source=0, show=True, conf=0.5)
```

### Video Processing

```python
from ultralytics import YOLO

model = YOLO('yolo_peace_training/peace_detector/weights/best.pt')

# Process video
results = model.predict(source='input.mp4', save=True, conf=0.5)
```

## Dataset Statistics

After conversion, you'll have approximately:

| Split | Images | Annotations |
|-------|--------|-------------|
| Train | 70-80% | peace + peace_inverted |
| Val   | 10-15% | peace + peace_inverted |
| Test  | 10-15% | peace + peace_inverted |

## Training Tips

1. **Start Small**: Begin with `yolo11n.pt` and `subsample` dataset
2. **Monitor Training**: Use TensorBoard to track metrics
   ```bash
   tensorboard --logdir yolo_peace_training
   ```
3. **Early Stopping**: Training will stop if no improvement for 50 epochs
4. **Augmentation**: YOLO automatically applies data augmentation
5. **Batch Size**: Reduce if you get out-of-memory errors
6. **Image Size**: 640 is standard, use 1280 for higher accuracy (slower)

## Troubleshooting

### Out of Memory

```bash
# Reduce batch size
python tools/train_yolo_peace.py --batch 8

# Or use smaller model
python tools/train_yolo_peace.py --model yolo11n.pt --batch 8
```

### Slow Download

```bash
# Use subsample dataset instead of full
python tools/download_hagrid_peace.py --dataset_type subsample
```

### Missing Annotations

Make sure annotations are downloaded:
- Check `hagrid_peace/ann_train_val/`
- Check `hagrid_peace/ann_test/`

### GPU Not Detected

```bash
# Check CUDA availability
python -c "import torch; print(torch.cuda.is_available())"

# Use CPU if GPU unavailable
python tools/train_yolo_peace.py --device cpu
```

## File Structure

```
.
├── tools/download_hagrid_peace.py      # Download HaGRID subset
├── tools/convert_hagrid_to_yolo.py     # Convert to YOLO format
├── tools/train_yolo_peace.py           # Train YOLO model
├── requirements_peace_training.txt
├── README_PEACE_TRAINING.md
│
├── hagrid_peace/                 # Downloaded HaGRID data
│   ├── train/
│   ├── val/
│   ├── test/
│   └── ann_*/
│
├── yolo_peace_dataset/           # YOLO format dataset
│   ├── images/
│   ├── labels/
│   └── dataset.yaml
│
└── yolo_peace_training/          # Training results
    └── peace_detector/
        ├── weights/
        │   ├── best.pt
        │   └── last.pt
        └── results.png
```

## Performance Expectations

### Training Time (approximate)

| Model | GPU | Epochs | Time |
|-------|-----|--------|------|
| yolo11n | RTX 3090 | 100 | ~2-3 hours |
| yolo11s | RTX 3090 | 100 | ~4-5 hours |
| yolo11m | RTX 3090 | 100 | ~6-8 hours |

### Expected Results

With proper training, you should achieve:
- **mAP50**: 0.90-0.95
- **mAP50-95**: 0.70-0.85
- **Inference Speed**: 5-20ms per image (GPU)

## Citation

If you use this code or the HaGRID dataset, please cite:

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
```

## References

- **HaGRID Dataset**: https://github.com/hukenovs/hagrid
- **Ultralytics YOLO**: https://github.com/ultralytics/ultralytics
- **YOLO Documentation**: https://docs.ultralytics.com

## License

This training code is provided as-is. Please refer to:
- HaGRID dataset license: Creative Commons Attribution-ShareAlike 4.0
- Ultralytics YOLO license: AGPL-3.0 or Enterprise License

## Support

For issues:
1. Check this README's troubleshooting section
2. Refer to [Ultralytics documentation](https://docs.ultralytics.com)
3. Visit [HaGRID repository](https://github.com/hukenovs/hagrid)


