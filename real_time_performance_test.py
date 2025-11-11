"""
Real-time YOLO model performance testing script with camera.
Measures FPS, inference time, and displays performance metrics.
"""

import os
# Fix for OpenMP duplicate library warning
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import argparse
import time
from pathlib import Path
from collections import deque
import cv2
import numpy as np
from ultralytics import YOLO


class PerformanceMetrics:
    """Track and calculate performance metrics."""
    
    def __init__(self, window_size: int = 30):
        """
        Initialize performance metrics tracker.
        
        Args:
            window_size: Number of frames to average over for FPS calculation
        """
        self.window_size = window_size
        self.inference_times = deque(maxlen=window_size)
        self.frame_times = deque(maxlen=window_size)
        self.detection_counts = deque(maxlen=window_size)
        self.start_time = None
        self.total_frames = 0
        
    def update(self, inference_time: float, frame_time: float, num_detections: int):
        """Update metrics with new frame data."""
        self.inference_times.append(inference_time)
        self.frame_times.append(frame_time)
        self.detection_counts.append(num_detections)
        self.total_frames += 1
        
        if self.start_time is None:
            self.start_time = time.time()
    
    @property
    def fps(self) -> float:
        """Calculate current FPS."""
        if len(self.frame_times) < 2:
            return 0.0
        return len(self.frame_times) / sum(self.frame_times)
    
    @property
    def avg_inference_time(self) -> float:
        """Average inference time in milliseconds."""
        if not self.inference_times:
            return 0.0
        return np.mean(self.inference_times) * 1000
    
    @property
    def avg_detections(self) -> float:
        """Average number of detections per frame."""
        if not self.detection_counts:
            return 0.0
        return np.mean(self.detection_counts)
    
    @property
    def overall_fps(self) -> float:
        """Overall FPS since start."""
        if self.start_time is None or self.total_frames == 0:
            return 0.0
        elapsed = time.time() - self.start_time
        return self.total_frames / elapsed if elapsed > 0 else 0.0


def draw_performance_overlay(
    frame: np.ndarray,
    metrics: PerformanceMetrics,
    class_counts: dict
) -> np.ndarray:
    """
    Draw performance metrics overlay on frame.
    
    Args:
        frame: Input frame
        metrics: Performance metrics object
        class_counts: Dictionary of class counts
        
    Returns:
        Frame with overlay
    """
    overlay = frame.copy()
    height, width = frame.shape[:2]
    
    # Semi-transparent background for metrics
    panel_height = 200 + (len(class_counts) * 25)
    cv2.rectangle(overlay, (10, 10), (400, panel_height), (0, 0, 0), -1)
    cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
    
    # Text properties
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    font_thickness = 2
    line_height = 30
    x_offset = 20
    y_offset = 40
    
    # Display metrics
    metrics_text = [
        f"FPS (Current): {metrics.fps:.1f}",
        f"FPS (Overall): {metrics.overall_fps:.1f}",
        f"Inference Time: {metrics.avg_inference_time:.1f} ms",
        f"Total Frames: {metrics.total_frames}",
        f"Avg Detections: {metrics.avg_detections:.1f}",
        "",
        "Detections (Current Frame):"
    ]
    
    for i, text in enumerate(metrics_text):
        y_pos = y_offset + (i * line_height)
        cv2.putText(
            frame,
            text,
            (x_offset, y_pos),
            font,
            font_scale,
            (0, 255, 0),
            font_thickness
        )
    
    # Display class counts
    y_pos = y_offset + (len(metrics_text) * line_height)
    for class_name, count in class_counts.items():
        if count > 0:
            cv2.putText(
                frame,
                f"  {class_name}: {count}",
                (x_offset, y_pos),
                font,
                font_scale - 0.1,
                (255, 255, 0),
                font_thickness - 1
            )
            y_pos += line_height
    
    return frame


def run_real_time_performance_test(
    model_path: str,
    camera_id: int = 0,
    conf: float = 0.25,
    iou: float = 0.45,
    img_size: int = 640,
    show_labels: bool = True,
    save_video: bool = False,
    output_path: str = "performance_test_output.mp4"
):
    """
    Run real-time performance test with webcam.
    
    Args:
        model_path: Path to YOLO model weights
        camera_id: Camera device ID
        conf: Confidence threshold
        iou: IoU threshold for NMS
        img_size: Input image size for inference
        show_labels: Show bounding box labels
        save_video: Save output video
        output_path: Path to save output video
    """
    print(f"\n{'='*60}")
    print("YOLO Real-Time Performance Test")
    print(f"{'='*60}")
    print(f"Loading model: {model_path}")
    
    # Load model
    model = YOLO(model_path)
    
    # Get class names
    names = getattr(model, 'names', None)
    if not isinstance(names, dict):
        try:
            names = model.model.names
        except Exception:
            nc = getattr(model.model, 'nc', 1)
            names = {i: f'class_{i}' for i in range(nc)}
    
    print(f"Model loaded successfully!")
    print(f"Classes: {list(names.values())}")
    print(f"Confidence threshold: {conf}")
    print(f"IoU threshold: {iou}")
    print(f"Image size: {img_size}")
    
    # Generate colors for each class
    np.random.seed(42)
    colors = {
        i: tuple(map(int, np.random.randint(50, 255, 3)))
        for i in names.keys()
    }
    
    # Open camera
    print(f"\nOpening camera (ID: {camera_id})...")
    cap = cv2.VideoCapture(camera_id)
    
    if not cap.isOpened():
        print(f"Error: Could not open camera {camera_id}")
        return
    
    # Get camera properties
    cam_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    cam_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    cam_fps = int(cap.get(cv2.CAP_PROP_FPS))
    
    print(f"Camera resolution: {cam_width}x{cam_height}")
    print(f"Camera FPS: {cam_fps}")
    
    # Setup video writer if saving
    video_writer = None
    if save_video:
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        video_writer = cv2.VideoWriter(
            output_path,
            fourcc,
            20.0,
            (cam_width, cam_height)
        )
        print(f"Saving video to: {output_path}")
    
    print(f"\n{'='*60}")
    print("Starting real-time inference...")
    print("Press 'q' to quit")
    print("Press 's' to save current frame")
    print("Press 'p' to pause/resume")
    print(f"{'='*60}\n")
    
    # Initialize metrics tracker
    metrics = PerformanceMetrics(window_size=30)
    paused = False
    frame_count = 0
    
    try:
        while True:
            if not paused:
                frame_start = time.time()
                
                # Read frame
                ret, frame = cap.read()
                if not ret:
                    print("Error: Could not read frame")
                    break
                
                # Run inference
                inference_start = time.time()
                results = model.predict(
                    frame,
                    conf=conf,
                    iou=iou,
                    imgsz=img_size,
                    verbose=False
                )
                inference_time = time.time() - inference_start
                
                # Process results
                class_counts = {name: 0 for name in names.values()}
                total_detections = 0
                
                for result in results:
                    boxes = result.boxes
                    total_detections += len(boxes)
                    
                    for box in boxes:
                        # Get box data
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                        cls = int(box.cls[0])
                        conf_val = float(box.conf[0])
                        class_name = names.get(cls, f"class_{cls}")
                        class_counts[class_name] += 1
                        
                        # Draw bounding box
                        color = colors.get(cls, (255, 255, 255))
                        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                        
                        # Draw label if enabled
                        if show_labels:
                            label = f"{class_name}: {conf_val:.2f}"
                            label_size, _ = cv2.getTextSize(
                                label,
                                cv2.FONT_HERSHEY_SIMPLEX,
                                0.5,
                                2
                            )
                            label_y1 = max(y1 - label_size[1] - 10, 0)
                            label_y2 = y1
                            
                            cv2.rectangle(
                                frame,
                                (x1, label_y1),
                                (x1 + label_size[0], label_y2),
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
                
                # Update metrics
                frame_time = time.time() - frame_start
                metrics.update(inference_time, frame_time, total_detections)
                
                # Draw performance overlay
                frame = draw_performance_overlay(frame, metrics, class_counts)
                
                # Save frame if recording
                if video_writer is not None:
                    video_writer.write(frame)
                
                frame_count += 1
            
            # Display frame
            cv2.imshow('YOLO Performance Test', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                break
            elif key == ord('s'):
                # Save current frame
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                save_path = f"frame_{timestamp}.jpg"
                cv2.imwrite(save_path, frame)
                print(f"Frame saved: {save_path}")
            elif key == ord('p'):
                # Toggle pause
                paused = not paused
                status = "paused" if paused else "resumed"
                print(f"Video {status}")
    
    except KeyboardInterrupt:
        print("\nInterrupted by user")
    
    finally:
        # Cleanup
        cap.release()
        if video_writer is not None:
            video_writer.release()
        cv2.destroyAllWindows()
        
        # Print final statistics
        print(f"\n{'='*60}")
        print("PERFORMANCE SUMMARY")
        print(f"{'='*60}")
        print(f"Total frames processed: {metrics.total_frames}")
        print(f"Overall FPS: {metrics.overall_fps:.2f}")
        print(f"Average inference time: {metrics.avg_inference_time:.2f} ms")
        print(f"Average detections per frame: {metrics.avg_detections:.2f}")
        
        if metrics.start_time:
            total_time = time.time() - metrics.start_time
            print(f"Total runtime: {total_time:.2f} seconds")
        
        if save_video:
            print(f"\nVideo saved to: {output_path}")
        
        print(f"{'='*60}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Real-time YOLO performance testing with webcam"
    )
    
    parser.add_argument(
        "--model",
        type=str,
        required=True,
        help="Path to YOLO model weights (.pt file)"
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Camera device ID (default: 0)"
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.5,
        help="Confidence threshold (default: 0.5)"
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=0.4,
        help="IoU threshold for NMS (default: 0.4)"
    )
    parser.add_argument(
        "--img-size",
        type=int,
        default=640,
        help="Input image size for inference (default: 640)"
    )
    parser.add_argument(
        "--no-labels",
        action="store_true",
        help="Hide bounding box labels (faster rendering)"
    )
    parser.add_argument(
        "--save-video",
        action="store_true",
        help="Save output video"
    )
    parser.add_argument(
        "--output",
        type=str,
        default="performance_test_output.mp4",
        help="Output video path (default: performance_test_output.mp4)"
    )
    
    args = parser.parse_args()
    
    # Validate model path
    if not Path(args.model).exists():
        print(f"Error: Model not found at {args.model}")
        return
    
    # Run performance test
    run_real_time_performance_test(
        model_path=args.model,
        camera_id=args.camera,
        conf=args.conf,
        iou=args.iou,
        img_size=args.img_size,
        show_labels=not args.no_labels,
        save_video=args.save_video,
        output_path=args.output
    )


if __name__ == "__main__":
    main()

