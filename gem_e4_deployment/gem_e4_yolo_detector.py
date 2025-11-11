"""
YOLO Object Detection for GEM E4 Autonomous Vehicle
Optimized for real-time inference on embedded systems with robust error handling.
"""

import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import argparse
import time
import json
from pathlib import Path
from collections import deque
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import cv2
import numpy as np
from ultralytics import YOLO


class VehicleLogger:
    """Logging system for autonomous vehicle data."""
    
    def __init__(self, log_dir: str = "gem_e4_logs", enable_logging: bool = True):
        """
        Initialize vehicle logger.
        
        Args:
            log_dir: Directory for log files
            enable_logging: Enable/disable logging
        """
        self.enable_logging = enable_logging
        if not enable_logging:
            return
            
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create session directory
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = self.log_dir / f"session_{timestamp}"
        self.session_dir.mkdir(exist_ok=True)
        
        # Initialize log files
        self.detection_log = self.session_dir / "detections.jsonl"
        self.performance_log = self.session_dir / "performance.jsonl"
        self.event_log = self.session_dir / "events.txt"
        
        self.log_event("Session started", "INFO")
    
    def log_event(self, message: str, level: str = "INFO"):
        """Log an event message."""
        if not self.enable_logging:
            return
            
        timestamp = datetime.now().isoformat()
        log_entry = f"[{timestamp}] [{level}] {message}\n"
        
        with open(self.event_log, 'a') as f:
            f.write(log_entry)
        
        print(f"{log_entry.strip()}")
    
    def log_detection(self, frame_id: int, detections: List[Dict]):
        """Log detection results."""
        if not self.enable_logging or not detections:
            return
            
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "frame_id": frame_id,
            "detections": detections
        }
        
        with open(self.detection_log, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')
    
    def log_performance(self, frame_id: int, metrics: Dict):
        """Log performance metrics."""
        if not self.enable_logging:
            return
            
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "frame_id": frame_id,
            **metrics
        }
        
        with open(self.performance_log, 'a') as f:
            f.write(json.dumps(log_entry) + '\n')


class PerformanceTracker:
    """Track real-time performance metrics."""
    
    def __init__(self, window_size: int = 30):
        """
        Initialize performance tracker.
        
        Args:
            window_size: Rolling window size for metrics
        """
        self.window_size = window_size
        self.inference_times = deque(maxlen=window_size)
        self.total_times = deque(maxlen=window_size)
        self.detection_counts = deque(maxlen=window_size)
        self.start_time = time.time()
        self.frame_count = 0
    
    def update(self, inference_time: float, total_time: float, num_detections: int):
        """Update metrics with new frame data."""
        self.inference_times.append(inference_time)
        self.total_times.append(total_time)
        self.detection_counts.append(num_detections)
        self.frame_count += 1
    
    @property
    def avg_fps(self) -> float:
        """Calculate average FPS."""
        if len(self.total_times) < 2:
            return 0.0
        return len(self.total_times) / sum(self.total_times)
    
    @property
    def avg_inference_ms(self) -> float:
        """Average inference time in milliseconds."""
        if not self.inference_times:
            return 0.0
        return np.mean(self.inference_times) * 1000
    
    @property
    def avg_detections(self) -> float:
        """Average detections per frame."""
        if not self.detection_counts:
            return 0.0
        return np.mean(self.detection_counts)
    
    def get_metrics(self) -> Dict:
        """Get all metrics as dictionary."""
        return {
            "fps": self.avg_fps,
            "inference_ms": self.avg_inference_ms,
            "avg_detections": self.avg_detections,
            "total_frames": self.frame_count,
            "uptime_seconds": time.time() - self.start_time
        }


class CameraManager:
    """Manage camera input with error handling."""
    
    def __init__(self, camera_source: str = "0", width: int = 1280, height: int = 720):
        """
        Initialize camera manager.
        
        Args:
            camera_source: Camera device ID or RTSP URL
            width: Frame width
            height: Frame height
        """
        # Parse camera source (int for device ID, string for IP camera)
        try:
            self.camera_id = int(camera_source)
            self.is_ip_camera = False
        except ValueError:
            self.camera_id = camera_source
            self.is_ip_camera = True
        
        self.width = width
        self.height = height
        self.cap = None
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
    
    def connect(self) -> bool:
        """Connect to camera."""
        print(f"Connecting to camera: {self.camera_id}")
        
        if self.is_ip_camera:
            self.cap = cv2.VideoCapture(self.camera_id)
        else:
            self.cap = cv2.VideoCapture(self.camera_id, cv2.CAP_DSHOW)  # DirectShow for Windows
        
        if not self.cap.isOpened():
            print(f"Error: Could not open camera {self.camera_id}")
            return False
        
        # Set camera properties
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
        self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Minimize latency
        
        # Verify actual resolution
        actual_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        actual_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(f"Camera resolution: {actual_width}x{actual_height}")
        
        self.reconnect_attempts = 0
        return True
    
    def read_frame(self) -> Tuple[bool, Optional[np.ndarray]]:
        """Read frame with automatic reconnection."""
        if self.cap is None or not self.cap.isOpened():
            if self.reconnect_attempts < self.max_reconnect_attempts:
                print("Attempting to reconnect to camera...")
                self.reconnect_attempts += 1
                time.sleep(1)
                if self.connect():
                    return self.read_frame()
            return False, None
        
        ret, frame = self.cap.read()
        
        if not ret:
            print("Failed to read frame")
            if self.reconnect_attempts < self.max_reconnect_attempts:
                self.reconnect_attempts += 1
                time.sleep(1)
                if self.connect():
                    return self.read_frame()
            return False, None
        
        self.reconnect_attempts = 0
        return True, frame
    
    def release(self):
        """Release camera resources."""
        if self.cap is not None:
            self.cap.release()
            print("Camera released")


class GEME4Detector:
    """Main YOLO detector for GEM E4 vehicle."""
    
    def __init__(
        self,
        model_path: str,
        camera_source: str = "0",
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.4,
        img_size: int = 640,
        enable_logging: bool = True,
        save_video: bool = False,
        display: bool = True
    ):
        """
        Initialize GEM E4 detector.
        
        Args:
            model_path: Path to YOLO model
            camera_source: Camera device ID or RTSP URL
            conf_threshold: Confidence threshold
            iou_threshold: IoU threshold for NMS
            img_size: Input size for inference
            enable_logging: Enable data logging
            save_video: Save output video
            display: Display live video feed
        """
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.img_size = img_size
        self.display = display
        self.save_video = save_video
        
        # Initialize components
        print("="*70)
        print("GEM E4 YOLO Object Detector")
        print("="*70)
        
        # Load model
        print(f"Loading model: {model_path}")
        self.model = YOLO(model_path)
        
        # Get class names
        self.names = self._get_class_names()
        print(f"Detected classes: {list(self.names.values())}")
        
        # Generate colors for visualization
        np.random.seed(42)
        self.colors = {
            i: tuple(map(int, np.random.randint(50, 255, 3)))
            for i in self.names.keys()
        }
        
        # Initialize camera
        self.camera = CameraManager(camera_source)
        if not self.camera.connect():
            raise RuntimeError("Failed to connect to camera")
        
        # Initialize logger
        self.logger = VehicleLogger(enable_logging=enable_logging)
        
        # Initialize performance tracker
        self.tracker = PerformanceTracker()
        
        # Video writer
        self.video_writer = None
        if save_video:
            self._setup_video_writer()
        
        self.running = False
    
    def _get_class_names(self) -> Dict[int, str]:
        """Extract class names from model."""
        names = getattr(self.model, 'names', None)
        if not isinstance(names, dict):
            try:
                names = self.model.model.names
            except Exception:
                nc = getattr(self.model.model, 'nc', 1)
                names = {i: f'class_{i}' for i in range(nc)}
        return names
    
    def _setup_video_writer(self):
        """Setup video writer for recording."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = self.logger.session_dir / f"recording_{timestamp}.mp4"
        
        fourcc = cv2.VideoWriter_fourcc(*'mp4v')
        self.video_writer = cv2.VideoWriter(
            str(output_path),
            fourcc,
            20.0,
            (self.camera.width, self.camera.height)
        )
        print(f"Recording to: {output_path}")
    
    def _draw_detections(
        self,
        frame: np.ndarray,
        detections: List[Dict]
    ) -> np.ndarray:
        """Draw bounding boxes and labels on frame."""
        for det in detections:
            x1, y1, x2, y2 = det['bbox']
            cls = det['class_id']
            conf = det['confidence']
            class_name = det['class_name']
            
            # Draw box
            color = self.colors.get(cls, (255, 255, 255))
            cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
            
            # Draw label
            label = f"{class_name}: {conf:.2f}"
            label_size, _ = cv2.getTextSize(
                label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
            )
            
            label_y1 = max(y1 - label_size[1] - 10, 0)
            cv2.rectangle(
                frame,
                (x1, label_y1),
                (x1 + label_size[0], y1),
                color,
                -1
            )
            cv2.putText(
                frame,
                label,
                (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2
            )
        
        return frame
    
    def _draw_overlay(
        self,
        frame: np.ndarray,
        metrics: Dict,
        class_counts: Dict[str, int]
    ) -> np.ndarray:
        """Draw performance overlay on frame."""
        overlay = frame.copy()
        
        # Semi-transparent panel
        panel_height = 180 + (len([c for c in class_counts.values() if c > 0]) * 25)
        cv2.rectangle(overlay, (10, 10), (400, panel_height), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        
        # Text properties
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 2
        line_height = 30
        x, y = 20, 40
        
        # Display metrics
        texts = [
            f"FPS: {metrics['fps']:.1f}",
            f"Inference: {metrics['inference_ms']:.1f} ms",
            f"Frames: {metrics['total_frames']}",
            f"Uptime: {metrics['uptime_seconds']:.1f}s",
            "",
            "Current Detections:"
        ]
        
        for i, text in enumerate(texts):
            cv2.putText(
                frame, text, (x, y + i*line_height),
                font, font_scale, (0, 255, 0), thickness
            )
        
        # Display class counts
        y_pos = y + len(texts) * line_height
        for class_name, count in class_counts.items():
            if count > 0:
                cv2.putText(
                    frame,
                    f"  {class_name}: {count}",
                    (x, y_pos),
                    font, font_scale - 0.1, (255, 255, 0), thickness - 1
                )
                y_pos += line_height
        
        return frame
    
    def process_frame(self, frame: np.ndarray) -> Tuple[np.ndarray, List[Dict], Dict]:
        """
        Process a single frame.
        
        Args:
            frame: Input frame
            
        Returns:
            Tuple of (annotated_frame, detections, class_counts)
        """
        # Run inference
        inference_start = time.time()
        results = self.model.predict(
            frame,
            conf=self.conf_threshold,
            iou=self.iou_threshold,
            imgsz=self.img_size,
            verbose=False
        )
        inference_time = time.time() - inference_start
        
        # Parse detections
        detections = []
        class_counts = {name: 0 for name in self.names.values()}
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                class_name = self.names.get(cls, f"class_{cls}")
                
                detection = {
                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                    'class_id': cls,
                    'class_name': class_name,
                    'confidence': conf
                }
                detections.append(detection)
                class_counts[class_name] += 1
        
        return inference_time, detections, class_counts
    
    def run(self):
        """Run main detection loop."""
        self.running = True
        self.logger.log_event("Starting detection loop")
        
        print("\n" + "="*70)
        print("DETECTION ACTIVE")
        print("Controls:")
        print("  'q' - Quit")
        print("  's' - Save current frame")
        print("  'p' - Pause/Resume")
        print("  'r' - Reset statistics")
        print("="*70 + "\n")
        
        paused = False
        
        try:
            while self.running:
                if not paused:
                    loop_start = time.time()
                    
                    # Read frame
                    ret, frame = self.camera.read_frame()
                    if not ret or frame is None:
                        self.logger.log_event("Failed to read frame", "ERROR")
                        break
                    
                    # Process frame
                    inference_time, detections, class_counts = self.process_frame(frame)
                    
                    # Update metrics
                    total_time = time.time() - loop_start
                    self.tracker.update(inference_time, total_time, len(detections))
                    
                    # Draw detections
                    frame = self._draw_detections(frame, detections)
                    
                    # Draw overlay
                    metrics = self.tracker.get_metrics()
                    frame = self._draw_overlay(frame, metrics, class_counts)
                    
                    # Log data
                    if self.tracker.frame_count % 30 == 0:  # Log every 30 frames
                        self.logger.log_detection(self.tracker.frame_count, detections)
                        self.logger.log_performance(self.tracker.frame_count, metrics)
                    
                    # Save video
                    if self.video_writer is not None:
                        self.video_writer.write(frame)
                
                # Display frame
                if self.display:
                    cv2.imshow('GEM E4 - YOLO Detector', frame)
                
                # Handle keyboard input
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    self.logger.log_event("User requested quit")
                    break
                elif key == ord('s'):
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    save_path = self.logger.session_dir / f"frame_{timestamp}.jpg"
                    cv2.imwrite(str(save_path), frame)
                    self.logger.log_event(f"Frame saved: {save_path}")
                elif key == ord('p'):
                    paused = not paused
                    status = "paused" if paused else "resumed"
                    self.logger.log_event(f"Detection {status}")
                elif key == ord('r'):
                    self.tracker = PerformanceTracker()
                    self.logger.log_event("Statistics reset")
        
        except KeyboardInterrupt:
            self.logger.log_event("Interrupted by user", "WARNING")
        
        except Exception as e:
            self.logger.log_event(f"Error in main loop: {str(e)}", "ERROR")
            raise
        
        finally:
            self.cleanup()
    
    def cleanup(self):
        """Cleanup resources."""
        self.running = False
        
        print("\n" + "="*70)
        print("SHUTTING DOWN")
        print("="*70)
        
        # Release camera
        self.camera.release()
        
        # Release video writer
        if self.video_writer is not None:
            self.video_writer.release()
        
        # Close windows
        cv2.destroyAllWindows()
        
        # Print final statistics
        metrics = self.tracker.get_metrics()
        print(f"\nFinal Statistics:")
        print(f"  Total frames: {metrics['total_frames']}")
        print(f"  Average FPS: {metrics['fps']:.2f}")
        print(f"  Average inference time: {metrics['inference_ms']:.2f} ms")
        print(f"  Total uptime: {metrics['uptime_seconds']:.1f} seconds")
        
        self.logger.log_event("Session ended")
        print(f"\nLogs saved to: {self.logger.session_dir}")
        print("="*70 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="YOLO Object Detection for GEM E4 Autonomous Vehicle"
    )
    
    parser.add_argument(
        "--model",
        type=str,
        default="saved_models/multi_class_detector_best.pt",
        help="Path to YOLO model (.pt file)"
    )
    parser.add_argument(
        "--camera",
        type=str,
        default="0",
        help="Camera source (device ID or RTSP URL)"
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
        help="Input image size (default: 640)"
    )
    parser.add_argument(
        "--no-display",
        action="store_true",
        help="Disable video display (for headless operation)"
    )
    parser.add_argument(
        "--save-video",
        action="store_true",
        help="Save output video"
    )
    parser.add_argument(
        "--no-logging",
        action="store_true",
        help="Disable data logging"
    )
    
    args = parser.parse_args()
    
    # Validate model
    if not Path(args.model).exists():
        print(f"Error: Model not found at {args.model}")
        print("\nAvailable models:")
        print("  - saved_models/multi_class_detector_best.pt")
        print("  - best.pt")
        print("  - yolo11s.pt")
        return
    
    # Initialize and run detector
    detector = GEME4Detector(
        model_path=args.model,
        camera_source=args.camera,
        conf_threshold=args.conf,
        iou_threshold=args.iou,
        img_size=args.img_size,
        enable_logging=not args.no_logging,
        save_video=args.save_video,
        display=not args.no_display
    )
    
    detector.run()


if __name__ == "__main__":
    main()

