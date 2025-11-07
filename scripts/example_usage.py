"""
Example usage of the multi-class detector.
This script demonstrates common use cases.
"""

from ultralytics import YOLO
from pathlib import Path


def example_1_basic_inference():
    """Example 1: Basic inference on a single image."""
    print("\n" + "="*60)
    print("Example 1: Basic Inference")
    print("="*60)
    
    # Load model
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        print("Please train a model first using train_combined_detector.py")
        return
    
    model = YOLO(model_path)
    
    # Run inference
    results = model("test_image.jpg")
    
    # Process results
    for result in results:
        boxes = result.boxes
        print(f"\nDetected {len(boxes)} objects:")
        
        class_names = ['peace', 'peace_inverted', 'stop_sign', 'traffic_cone']
        
        for box in boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            xyxy = box.xyxy[0].tolist()
            
            print(f"  {class_names[cls]}: {conf:.2f} at {xyxy}")


def example_2_batch_processing():
    """Example 2: Process multiple images in a directory."""
    print("\n" + "="*60)
    print("Example 2: Batch Processing")
    print("="*60)
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Process all images in a directory
    image_dir = Path("test_images")
    
    if not image_dir.exists():
        print(f"Directory not found: {image_dir}")
        return
    
    for img_path in image_dir.glob("*.jpg"):
        print(f"\nProcessing: {img_path.name}")
        results = model(str(img_path), save=True)
        
        for result in results:
            boxes = result.boxes
            print(f"  Detected {len(boxes)} objects")


def example_3_video_processing():
    """Example 3: Process a video file."""
    print("\n" + "="*60)
    print("Example 3: Video Processing")
    print("="*60)
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Process video
    video_path = "test_video.mp4"
    
    if not Path(video_path).exists():
        print(f"Video not found: {video_path}")
        return
    
    results = model.predict(
        source=video_path,
        save=True,
        conf=0.5,
        project="video_results"
    )
    
    print(f"Processed video, results saved to video_results/")


def example_4_webcam_realtime():
    """Example 4: Real-time detection on webcam."""
    print("\n" + "="*60)
    print("Example 4: Webcam Real-time Detection")
    print("="*60)
    print("Press 'q' to quit")
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Run on webcam (source=0)
    results = model.predict(
        source=0,
        show=True,
        conf=0.5
    )


def example_5_custom_confidence():
    """Example 5: Inference with custom confidence threshold."""
    print("\n" + "="*60)
    print("Example 5: Custom Confidence Threshold")
    print("="*60)
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Try different confidence thresholds
    confidence_thresholds = [0.1, 0.25, 0.5, 0.75]
    
    for conf in confidence_thresholds:
        print(f"\nConfidence threshold: {conf}")
        results = model("test_image.jpg", conf=conf, verbose=False)
        
        for result in results:
            boxes = result.boxes
            print(f"  Detected {len(boxes)} objects")


def example_6_export_model():
    """Example 6: Export model to different formats."""
    print("\n" + "="*60)
    print("Example 6: Export Model")
    print("="*60)
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Export to ONNX
    print("\nExporting to ONNX...")
    onnx_path = model.export(format='onnx', imgsz=640)
    print(f"Exported to: {onnx_path}")
    
    # Export to TensorRT (requires TensorRT installed)
    # print("\nExporting to TensorRT...")
    # trt_path = model.export(format='engine', imgsz=640)
    # print(f"Exported to: {trt_path}")
    
    # Export to TFLite
    # print("\nExporting to TFLite...")
    # tflite_path = model.export(format='tflite', imgsz=640)
    # print(f"Exported to: {tflite_path}")


def example_7_filter_by_class():
    """Example 7: Filter detections by specific class."""
    print("\n" + "="*60)
    print("Example 7: Filter by Class")
    print("="*60)
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Run inference
    results = model("test_image.jpg")
    
    # Filter for specific classes
    target_classes = [2, 3]  # stop_sign and traffic_cone
    class_names = ['peace', 'peace_inverted', 'stop_sign', 'traffic_cone']
    
    print(f"\nFiltering for: {[class_names[i] for i in target_classes]}")
    
    for result in results:
        boxes = result.boxes
        
        for box in boxes:
            cls = int(box.cls[0])
            
            if cls in target_classes:
                conf = float(box.conf[0])
                xyxy = box.xyxy[0].tolist()
                print(f"  {class_names[cls]}: {conf:.2f} at {xyxy}")


def example_8_get_statistics():
    """Example 8: Get detection statistics."""
    print("\n" + "="*60)
    print("Example 8: Detection Statistics")
    print("="*60)
    
    model_path = "combined_detector_training/multi_class_detector/weights/best.pt"
    
    if not Path(model_path).exists():
        print(f"Model not found at {model_path}")
        return
    
    model = YOLO(model_path)
    
    # Process multiple images
    image_dir = Path("test_images")
    
    if not image_dir.exists():
        print(f"Directory not found: {image_dir}")
        return
    
    total_detections = 0
    class_counts = {
        'peace': 0,
        'peace_inverted': 0,
        'stop_sign': 0,
        'traffic_cone': 0
    }
    
    class_names = ['peace', 'peace_inverted', 'stop_sign', 'traffic_cone']
    
    for img_path in image_dir.glob("*.jpg"):
        results = model(str(img_path), verbose=False)
        
        for result in results:
            boxes = result.boxes
            total_detections += len(boxes)
            
            for box in boxes:
                cls = int(box.cls[0])
                class_counts[class_names[cls]] += 1
    
    print(f"\nTotal detections: {total_detections}")
    print("\nPer-class counts:")
    for class_name, count in class_counts.items():
        percentage = (count / total_detections * 100) if total_detections > 0 else 0
        print(f"  {class_name}: {count} ({percentage:.1f}%)")


def main():
    """Run all examples."""
    print("="*60)
    print("Multi-Class Detector - Example Usage")
    print("="*60)
    print("\nThis script demonstrates common use cases.")
    print("Make sure you have trained a model first!")
    
    examples = [
        ("Basic Inference", example_1_basic_inference),
        ("Batch Processing", example_2_batch_processing),
        ("Video Processing", example_3_video_processing),
        ("Webcam Real-time", example_4_webcam_realtime),
        ("Custom Confidence", example_5_custom_confidence),
        ("Export Model", example_6_export_model),
        ("Filter by Class", example_7_filter_by_class),
        ("Get Statistics", example_8_get_statistics),
    ]
    
    print("\nAvailable examples:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"  {i}. {name}")
    
    print("\nTo run a specific example, uncomment it in the code.")
    print("Or run all examples by uncommenting the loop below.")
    
    # Uncomment to run specific examples:
    # example_1_basic_inference()
    # example_2_batch_processing()
    # example_5_custom_confidence()
    # example_6_export_model()
    
    # Or run all (except webcam):
    # for name, func in examples:
    #     if name != "Webcam Real-time":
    #         try:
    #             func()
    #         except Exception as e:
    #             print(f"Error in {name}: {e}")


if __name__ == "__main__":
    main()

