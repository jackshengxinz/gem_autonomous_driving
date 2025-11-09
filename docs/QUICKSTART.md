# Quick Start Guide: Multi-Class Object Detection

Train YOLO to detect: **peace gestures**, **stop signs**, and **traffic cones**

## 🚀 5-Minute Setup

### 1. Install Dependencies

```bash
pip install -r requirements_peace_training.txt
```

### 2. Download Peace Gestures (Reduced Size)

```bash
python tools/download_hagrid_peace.py \
    --output_dir hagrid_peace \
    --dataset_type subsample
```

**Downloads:** ~5-10GB instead of 82GB full dataset

### 3. Convert to YOLO Format

```bash
python tools/convert_hagrid_to_yolo.py \
    --hagrid_dir hagrid_peace \
    --output_dir yolo_peace_dataset
```

### 4. Get Traffic Datasets

**Easiest Option - Roboflow Universe:**

1. Visit https://universe.roboflow.com/
2. Search "stop sign detection" → Download YOLO format
3. Search "traffic cone detection" → Download YOLO format

**Alternative - Use Existing YOLO Datasets:**

If you already have YOLO format datasets for stop signs and cones, skip to step 5.

### 5. Merge All Datasets

```bash
python tools/merge_datasets.py \
    --hagrid yolo_peace_dataset \
    --stop_signs path/to/stop_signs \
    --traffic_cones path/to/cones \
    --output combined_dataset
```

### 6. Train!

```bash
python train_combined_detector.py \
    --dataset combined_dataset/dataset.yaml \
    --model yolo11s.pt \
    --epochs 150 \
    --batch 16
```

**Training time:** ~5-7 hours on RTX 3090

### 7. Test Your Model

```python
from ultralytics import YOLO

model = YOLO('combined_detector_training/multi_class_detector/weights/best.pt')
results = model('test_image.jpg')
results[0].show()
```

## 🎯 What You Get

A trained model that detects:
- ✌️ Peace gesture
- 🖖 Peace inverted gesture
- 🛑 Stop signs
- 🚧 Traffic cones

## 📊 Expected Results

- **mAP50**: 0.85-0.92
- **Inference Speed**: 5-20ms per image (GPU)
- **Model Size**: 18MB (yolo11s)

## 💡 Tips

1. **Start small**: Use `subsample` dataset and `yolo11n.pt` for quick testing
2. **Monitor training**: Run `tensorboard --logdir combined_detector_training`
3. **Adjust batch size**: If OOM error, reduce `--batch` to 8 or 4
4. **Use GPU**: Training on CPU is 10-20x slower

## 🐛 Common Issues

**Out of Memory?**
```bash
python train_combined_detector.py --batch 8 --model yolo11n.pt
```

**Slow download?**
```bash
# Use subsample instead of full dataset
python tools/download_hagrid_peace.py --dataset_type subsample
```

**Missing traffic datasets?**
- Check `traffic_data/DOWNLOAD_INSTRUCTIONS.md`
- Use Roboflow Universe (easiest)
- Or download from COCO/Open Images

## 📚 Full Documentation

- **Complete guide**: `README_COMBINED_DETECTOR.md`
- **Peace gestures only**: `README_PEACE_TRAINING.md`
- **Traffic datasets**: `traffic_data/DOWNLOAD_INSTRUCTIONS.md`

## 🎓 Next Steps

After training:
1. Validate: `python train_combined_detector.py --mode validate --weights path/to/best.pt`
2. Export: `model.export(format='onnx')`
3. Deploy to your application

Happy detecting! 🚀

