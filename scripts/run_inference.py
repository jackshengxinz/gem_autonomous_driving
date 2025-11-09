"""
Simple inference script for trained multi-class detector.
Supports images, videos, webcam, and directories.
"""

import argparse
from pathlib import Path
from ultralytics import YOLO
import cv2
import numpy as np


def run_inference(
    model_path: str,
    source: str,
    conf: float = 0.25,
    iou: float = 0.45,
    save: bool = True,
    show: bool = False,
    output_dir: str = "inference_results"
):
    """
    Run inference on images, videos, or webcam.
    
    Args:
        model_path: Path to trained model weights
        source: Input source (image path, video path, 0 for webcam, directory)
        conf: Confidence threshold
        iou: IoU threshold for NMS
        save: Save results
        show: Display results
        output_dir: Output directory for results
    """
    # Load model
    print(f"Loading model: {model_path}")
    model = YOLO(model_path)

    # Auto-load class names from model; fallback to indices
    names = getattr(getattr(model, 'model', model), 'names', None)
    if not isinstance(names, dict):
        try:
            # Attempt to get names from a quick dry run
            names = getattr(model, 'names', None)
        except Exception:
            names = None
    if not isinstance(names, dict):
        nc = int(getattr(getattr(model, 'model', model), 'nc', 0) or 0)
        names = {i: f'class_{i}' for i in range(nc)}

    # Deterministic per-class colors (BGR) for optional drawing
    class_colors = {i: (int(37 * i) % 256, int(17 * i) % 256, int(97 * i) % 256) for i in names.keys()}
    
    print(f"Running inference on: {source}")
    print(f"Confidence threshold: {conf}")
    print(f"IoU threshold: {iou}")
    
    # Run prediction
    results = model.predict(
        source=source,
        conf=conf,
        iou=iou,
        save=save,
        show=show,
        project=output_dir,
        name="predictions",
        verbose=True
    )
    
    # Print detection summary
    print(f"\n{'='*60}")
    print("DETECTION SUMMARY")
    print(f"{'='*60}")
    
    total_detections = 0
    class_counts = {name: 0 for name in names.values()}
    
    for i, result in enumerate(results):
        boxes = result.boxes
        num_detections = len(boxes)
        total_detections += num_detections
        
        if num_detections > 0:
            print(f"\nImage {i+1}: {num_detections} detections")
            
            for box in boxes:
                cls = int(box.cls[0])
                conf_val = float(box.conf[0])
                class_name = names.get(cls, f"class_{cls}")
                class_counts[class_name] += 1
                
                xyxy = box.xyxy[0].cpu().numpy()
                print(f"  {class_name}: {conf_val:.2f} at [{xyxy[0]:.0f}, {xyxy[1]:.0f}, {xyxy[2]:.0f}, {xyxy[3]:.0f}]")
    
    print(f"\n{'='*60}")
    print(f"Total detections: {total_detections}")
    print(f"\nPer-class counts:")
    for class_name, count in class_counts.items():
        if count > 0:
            print(f"  {class_name}: {count}")
    
    if save:
        print(f"\nResults saved to: {output_dir}/predictions")
    
    return results


def run_webcam_demo(
    model_path: str,
    conf: float = 0.25,
    camera_id: int = 0
):
    """
    Run real-time detection on webcam.
    
    Args:
        model_path: Path to trained model
        conf: Confidence threshold
        camera_id: Camera device ID
    """
    print(f"Loading model: {model_path}")
    model = YOLO(model_path)

    # Auto-load class names from model; fallback to indices
    names = getattr(getattr(model, 'model', model), 'names', None)
    if not isinstance(names, dict):
        try:
            names = getattr(model, 'names', None)
        except Exception:
            names = None
    if not isinstance(names, dict):
        nc = int(getattr(getattr(model, 'model', model), 'nc', 0) or 0)
        names = {i: f'class_{i}' for i in range(nc)}

    # Deterministic per-class colors (BGR) for drawing
    class_colors = {i: (int(37 * i) % 256, int(17 * i) % 256, int(97 * i) % 256) for i in names.keys()}
    
    # Open webcam
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        print(f"Error: Could not open camera {camera_id}")
        return
    
    print(f"\nWebcam demo started (camera {camera_id})")
    print("Press 'q' to quit")
    
    frame_count = 0
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame")
            break
        
        # Run inference
        results = model.predict(frame, conf=conf, verbose=False)
        
        # Draw results
        for result in results:
            boxes = result.boxes
            
            for box in boxes:
                # Get box coordinates
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                # Get class and confidence
                cls = int(box.cls[0])
                conf_val = float(box.conf[0])
                class_name = names.get(cls, f"class_{cls}")
                color = class_colors.get(cls, (255, 255, 255))
                
                # Draw bounding box
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                # Draw label
                label = f"{class_name}: {conf_val:.2f}"
                label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)
                cv2.rectangle(
                    frame,
                    (x1, y1 - label_size[1] - 10),
                    (x1 + label_size[0], y1),
                    color,
                    -1
                )
                cv2.putText(
                    frame,
                    label,
                    (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    2
                )
        
        # Display frame
        cv2.imshow('Multi-Class Detector', frame)
        
        # Check for quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        
        frame_count += 1
    
    cap.release()
    cv2.destroyAllWindows()
    print(f"\nProcessed {frame_count} frames")


def main():
    parser = argparse.ArgumentParser(
        description="Run inference with trained multi-class detector"
    )
    
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Path to trained model weights (.pt file)"
    )
    parser.add_argument(
        "--source",
        type=str,
        default="0",
        help="Input source: image path, video path, directory, or 0 for webcam"
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.25,
        help="Confidence threshold (0-1)"
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=0.45,
        help="IoU threshold for NMS (0-1)"
    )
    parser.add_argument(
        "--save",
        action="store_true",
        default=True,
        help="Save results"
    )
    parser.add_argument(
        "--show",
        action="store_true",
        help="Display results"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="inference_results",
        help="Output directory for results"
    )
    parser.add_argument(
        "--webcam",
        action="store_true",
        help="Run webcam demo mode"
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Camera device ID for webcam mode"
    )
    
    args = parser.parse_args()
    
    # Check if model exists
    if not Path(args.model).exists():
        print(f"Error: Model not found at {args.model}")
        print("\nExpected path example:")
        print("  combined_detector_training/multi_class_detector/weights/best.pt")
        return
    
    # Run webcam demo or regular inference
    if args.webcam:
        run_webcam_demo(
            model_path=args.model,
            conf=args.conf,
            camera_id=args.camera
        )
    else:
        run_inference(
            model_path=args.model,
            source=args.source,
            conf=args.conf,
            iou=args.iou,
            save=args.save,
            show=args.show,
            output_dir=args.output
        )


if __name__ == "__main__":
    main()

