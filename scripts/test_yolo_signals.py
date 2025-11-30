#!/usr/bin/env python3
"""
Real-time Camera YOLO detector for gesture / stop sign / traffic cone.

Example:
  python test_yolo_realtime.py --model saved_models/multi_class_detector_best.pt --camera 0
"""

from __future__ import annotations

import os
# --- FIX FOR OMP ERROR #15 ---
# This must be done BEFORE importing torch or ultralytics
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import argparse
from pathlib import Path
import sys

import cv2
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Real-time YOLO signals check.")
    parser.add_argument(
        "--model",
        type=Path,
        required=True,
        help="Path to YOLO .pt model (e.g., saved_models/multi_class_detector_best.pt)",
    )
    parser.add_argument(
        "--camera",
        type=int,
        default=0,
        help="Camera index (default: 0 for webcam, 1 for external).",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.5,
        help="Confidence threshold (default: 0.5).",
    )
    parser.add_argument(
        "--imgsz",
        type=int,
        default=640,
        help="Inference image size (default: 640).",
    )
    parser.add_argument(
        "--names",
        nargs=3,
        metavar=("GESTURE", "STOP_SIGN", "TRAFFIC_CONE"),
        default=["gesture", "stop_sign", "traffic_cone"],
        help="Override class names if your model uses different labels.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    # 1. Load Model
    if not args.model.exists():
        raise FileNotFoundError(f"Model not found: {args.model}")
    
    print(f"Loading model: {args.model}...")
    model = YOLO(str(args.model))

    # 2. Open Camera
    print(f"Opening camera {args.camera}...")
    cap = cv2.VideoCapture(args.camera)

    if not cap.isOpened():
        print(f"Error: Could not open camera {args.camera}")
        sys.exit(1)

    # Map indices to names based on the expected training order: 0, 1, 2
    # Ensure your model's yaml matches this order, or adjust logic to use model.names
    target_map = {0: args.names[0], 1: args.names[1], 2: args.names[2]}

    print("Starting inference. Press 'q' to exit.")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                print("Failed to grab frame.")
                break

            # 3. Run Inference
            # stream=True is generally more efficient for video loops
            results = model.predict(frame, conf=args.conf, imgsz=args.imgsz, verbose=False)
            
            # Reset signals for this frame
            gesture = False
            stop_sign = False
            traffic_cone = False
            
            # Process detections
            for result in results:
                for box in result.boxes:
                    cls_id = int(box.cls[0])
                    conf = float(box.conf[0])
                    
                    # Identify the object
                    detected_name = target_map.get(cls_id, "unknown")
                    
                    # Set Flags
                    if detected_name == args.names[0]:
                        gesture = True
                    elif detected_name == args.names[1]:
                        stop_sign = True
                    elif detected_name == args.names[2]:
                        traffic_cone = True

            # 4. Send Signals / Act on logic
            # Here we print to console, but you could send UART/Socket/GPIO signals here
            status_text = []
            if gesture:
                status_text.append("GESTURE DETECTED")
                print(">>> SIGNAL: Gesture Command Recognized")
            if stop_sign:
                status_text.append("STOP SIGN")
                print(">>> SIGNAL: Stop Vehicle")
            if traffic_cone:
                status_text.append("CONE")
                print(">>> SIGNAL: Avoid Obstacle")

            # 5. Visualization
            # Plot the bounding boxes on the frame
            annotated_frame = results[0].plot()

            # Add a HUD (Heads Up Display) for the detected signals
            if status_text:
                cv2.putText(annotated_frame, f"SIGNAL: {', '.join(status_text)}", (10, 30), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            else:
                 cv2.putText(annotated_frame, "Searching...", (10, 30), 
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

            cv2.imshow("YOLO Real-Time Detection", annotated_frame)

            # Exit condition
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print("Camera released and windows closed.")


if __name__ == "__main__":
    main()