"""
YOLO Object Detection for GEM E4 Autonomous Vehicle with ROS2 Integration
Subscribes to camera topics and publishes detection results.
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

# ROS2 imports
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy
from sensor_msgs.msg import Image, CompressedImage
from vision_msgs.msg import Detection2DArray, Detection2D, ObjectHypothesisWithPose
from std_msgs.msg import Header
from geometry_msgs.msg import Pose2D
from cv_bridge import CvBridge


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


class GEME4DetectorROS2(Node):
    """ROS2 node for YOLO detection on GEM E4 vehicle."""
    
    def __init__(
        self,
        model_path: str,
        camera_topic: str = "/camera/image_raw",
        use_compressed: bool = False,
        conf_threshold: float = 0.5,
        iou_threshold: float = 0.4,
        img_size: int = 640,
        enable_logging: bool = True,
        save_video: bool = False,
        display: bool = True,
        publish_annotated: bool = True
    ):
        """
        Initialize GEM E4 ROS2 detector node.
        
        Args:
            model_path: Path to YOLO model
            camera_topic: ROS2 camera topic to subscribe to
            use_compressed: Whether to use compressed image topic
            conf_threshold: Confidence threshold
            iou_threshold: IoU threshold for NMS
            img_size: Input size for inference
            enable_logging: Enable data logging
            save_video: Save output video
            display: Display live video feed
            publish_annotated: Publish annotated images
        """
        super().__init__('gem_e4_yolo_detector')
        
        self.model_path = model_path
        self.conf_threshold = conf_threshold
        self.iou_threshold = iou_threshold
        self.img_size = img_size
        self.display = display
        self.save_video = save_video
        self.publish_annotated = publish_annotated
        self.use_compressed = use_compressed
        
        # Initialize components
        self.get_logger().info("="*70)
        self.get_logger().info("GEM E4 YOLO Object Detector - ROS2 Node")
        self.get_logger().info("="*70)
        
        # Load YOLO model
        self.get_logger().info(f"Loading model: {model_path}")
        self.model = YOLO(model_path)
        
        # Get class names
        self.names = self._get_class_names()
        self.get_logger().info(f"Detected classes: {list(self.names.values())}")
        
        # Generate colors for visualization
        np.random.seed(42)
        self.colors = {
            i: tuple(map(int, np.random.randint(50, 255, 3)))
            for i in self.names.keys()
        }
        
        # Initialize CV Bridge
        self.bridge = CvBridge()
        
        # Initialize logger
        self.logger = VehicleLogger(enable_logging=enable_logging)
        
        # Initialize performance tracker
        self.tracker = PerformanceTracker()
        
        # QoS profile for camera subscription (best effort for real-time)
        qos_profile = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=1
        )
        
        # Create subscribers based on image type
        if use_compressed:
            self.get_logger().info(f"Subscribing to compressed image topic: {camera_topic}")
            self.image_sub = self.create_subscription(
                CompressedImage,
                camera_topic,
                self.compressed_image_callback,
                qos_profile
            )
        else:
            self.get_logger().info(f"Subscribing to raw image topic: {camera_topic}")
            self.image_sub = self.create_subscription(
                Image,
                camera_topic,
                self.image_callback,
                qos_profile
            )
        
        # Create publishers
        self.detection_pub = self.create_publisher(
            Detection2DArray,
            '/gem_e4/detections',
            10
        )
        
        if publish_annotated:
            if use_compressed:
                self.annotated_pub = self.create_publisher(
                    CompressedImage,
                    '/gem_e4/annotated_image/compressed',
                    10
                )
            else:
                self.annotated_pub = self.create_publisher(
                    Image,
                    '/gem_e4/annotated_image',
                    10
                )
        
        # Video writer
        self.video_writer = None
        if save_video:
            self._setup_video_writer()
        
        # Processing flags
        self.processing = False
        self.last_frame_time = time.time()
        
        self.get_logger().info("ROS2 node initialized successfully")
        self.get_logger().info("Waiting for camera images...")
    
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
        # Will be initialized with actual frame size on first frame
        self.video_writer_path = output_path
        self.get_logger().info(f"Video will be saved to: {output_path}")
    
    def image_callback(self, msg: Image):
        """Callback for raw image messages."""
        if self.processing:
            return  # Skip if still processing previous frame
        
        try:
            # Convert ROS Image to OpenCV
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            self.process_frame(frame, msg.header)
        except Exception as e:
            self.get_logger().error(f"Error in image callback: {str(e)}")
    
    def compressed_image_callback(self, msg: CompressedImage):
        """Callback for compressed image messages."""
        if self.processing:
            return  # Skip if still processing previous frame
        
        try:
            # Convert compressed image to OpenCV
            np_arr = np.frombuffer(msg.data, np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            self.process_frame(frame, msg.header)
        except Exception as e:
            self.get_logger().error(f"Error in compressed image callback: {str(e)}")
    
    def process_frame(self, frame: np.ndarray, header: Header):
        """
        Process a single frame from ROS2 topic.
        
        Args:
            frame: OpenCV image
            header: ROS2 message header
        """
        self.processing = True
        loop_start = time.time()
        
        try:
            # Initialize video writer with first frame
            if self.save_video and self.video_writer is None:
                h, w = frame.shape[:2]
                fourcc = cv2.VideoWriter_fourcc(*'mp4v')
                self.video_writer = cv2.VideoWriter(
                    str(self.video_writer_path),
                    fourcc,
                    20.0,
                    (w, h)
                )
            
            # Run YOLO inference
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
            
            # Update metrics
            total_time = time.time() - loop_start
            self.tracker.update(inference_time, total_time, len(detections))
            
            # Publish detections to ROS2
            self.publish_detections(detections, header)
            
            # Draw and publish annotated image
            if self.publish_annotated or self.display or self.save_video:
                annotated_frame = self._draw_detections(frame.copy(), detections)
                metrics = self.tracker.get_metrics()
                annotated_frame = self._draw_overlay(annotated_frame, metrics, class_counts)
                
                if self.publish_annotated:
                    self.publish_annotated_image(annotated_frame, header)
                
                if self.display:
                    cv2.imshow('GEM E4 - YOLO Detector (ROS2)', annotated_frame)
                    cv2.waitKey(1)
                
                if self.video_writer is not None:
                    self.video_writer.write(annotated_frame)
            
            # Log data periodically
            if self.tracker.frame_count % 30 == 0:
                self.logger.log_detection(self.tracker.frame_count, detections)
                self.logger.log_performance(self.tracker.frame_count, self.tracker.get_metrics())
                self.get_logger().info(
                    f"Frame {self.tracker.frame_count}: "
                    f"{len(detections)} detections, "
                    f"{self.tracker.avg_fps:.1f} FPS, "
                    f"{self.tracker.avg_inference_ms:.1f}ms"
                )
        
        except Exception as e:
            self.get_logger().error(f"Error processing frame: {str(e)}")
        
        finally:
            self.processing = False
    
    def publish_detections(self, detections: List[Dict], header: Header):
        """Publish detections as ROS2 Detection2DArray message."""
        detection_array = Detection2DArray()
        detection_array.header = header
        
        for det in detections:
            detection_msg = Detection2D()
            detection_msg.header = header
            
            # Set bounding box
            x1, y1, x2, y2 = det['bbox']
            detection_msg.bbox.center.position.x = float((x1 + x2) / 2)
            detection_msg.bbox.center.position.y = float((y1 + y2) / 2)
            detection_msg.bbox.size_x = float(x2 - x1)
            detection_msg.bbox.size_y = float(y2 - y1)
            
            # Set detection hypothesis
            hypothesis = ObjectHypothesisWithPose()
            hypothesis.hypothesis.class_id = str(det['class_id'])
            hypothesis.hypothesis.score = det['confidence']
            detection_msg.results.append(hypothesis)
            
            # Store class name in source_img for reference
            
            detection_array.detections.append(detection_msg)
        
        self.detection_pub.publish(detection_array)
    
    def publish_annotated_image(self, frame: np.ndarray, header: Header):
        """Publish annotated image."""
        try:
            if self.use_compressed:
                # Publish as compressed image
                msg = CompressedImage()
                msg.header = header
                msg.format = "jpeg"
                msg.data = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 85])[1].tobytes()
                self.annotated_pub.publish(msg)
            else:
                # Publish as raw image
                msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
                msg.header = header
                self.annotated_pub.publish(msg)
        except Exception as e:
            self.get_logger().error(f"Error publishing annotated image: {str(e)}")
    
    def _draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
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
            label_size, _ = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
            
            label_y1 = max(y1 - label_size[1] - 10, 0)
            cv2.rectangle(frame, (x1, label_y1), (x1 + label_size[0], y1), color, -1)
            cv2.putText(
                frame, label, (x1, y1 - 5),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2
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
                    frame, f"  {class_name}: {count}", (x, y_pos),
                    font, font_scale - 0.1, (255, 255, 0), thickness - 1
                )
                y_pos += line_height
        
        return frame
    
    def cleanup(self):
        """Cleanup resources."""
        self.get_logger().info("Shutting down...")
        
        # Release video writer
        if self.video_writer is not None:
            self.video_writer.release()
        
        # Close windows
        if self.display:
            cv2.destroyAllWindows()
        
        # Print final statistics
        metrics = self.tracker.get_metrics()
        self.get_logger().info("Final Statistics:")
        self.get_logger().info(f"  Total frames: {metrics['total_frames']}")
        self.get_logger().info(f"  Average FPS: {metrics['fps']:.2f}")
        self.get_logger().info(f"  Average inference time: {metrics['inference_ms']:.2f} ms")
        self.get_logger().info(f"  Total uptime: {metrics['uptime_seconds']:.1f} seconds")
        
        self.logger.log_event("Session ended")
        self.get_logger().info(f"Logs saved to: {self.logger.session_dir}")


def main(args=None):
    parser = argparse.ArgumentParser(
        description="YOLO Object Detection for GEM E4 with ROS2"
    )
    
    parser.add_argument(
        "--model",
        type=str,
        default="saved_models/multi_class_detector_best.pt",
        help="Path to YOLO model (.pt file)"
    )
    parser.add_argument(
        "--camera-topic",
        type=str,
        default="/camera/image_raw",
        help="ROS2 camera topic to subscribe to"
    )
    parser.add_argument(
        "--compressed",
        action="store_true",
        help="Use compressed image transport"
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
        help="Disable video display"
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
    parser.add_argument(
        "--no-publish-annotated",
        action="store_true",
        help="Don't publish annotated images"
    )
    
    parsed_args = parser.parse_args()
    
    # Validate model
    if not Path(parsed_args.model).exists():
        print(f"Error: Model not found at {parsed_args.model}")
        return
    
    # Initialize ROS2
    rclpy.init(args=args)
    
    try:
        # Create detector node
        detector = GEME4DetectorROS2(
            model_path=parsed_args.model,
            camera_topic=parsed_args.camera_topic,
            use_compressed=parsed_args.compressed,
            conf_threshold=parsed_args.conf,
            iou_threshold=parsed_args.iou,
            img_size=parsed_args.img_size,
            enable_logging=not parsed_args.no_logging,
            save_video=parsed_args.save_video,
            display=not parsed_args.no_display,
            publish_annotated=not parsed_args.no_publish_annotated
        )
        
        # Spin node
        rclpy.spin(detector)
    
    except KeyboardInterrupt:
        print("\nShutdown requested by user")
    
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
    
    finally:
        if 'detector' in locals():
            detector.cleanup()
        rclpy.shutdown()


if __name__ == "__main__":
    main()