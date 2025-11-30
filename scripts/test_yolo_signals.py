#!/usr/bin/env python3
"""
Quick, ROS-free check of YOLO outputs for gesture / stop sign / traffic cone.

Example:
  python scripts/test_yolo_signals.py --model saved_models/multi_class_detector_best.pt --image path/to/frame.jpg
"""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
from ultralytics import YOLO


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Test YOLO signals without ROS.")
    parser.add_argument(
        "--model",
        type=Path,
        required=True,
        help="Path to YOLO .pt model (e.g., saved_models/multi_class_detector_best.pt)",
    )
    parser.add_argument(
        "--image",
        type=Path,
        required=True,
        help="Path to an image to test.",
    )
    parser.add_argument(
        "--conf",
        type=float,
        default=0.4,
        help="Confidence threshold (default: 0.4).",
    )
    parser.add_argument(
        "--iou",
        type=float,
        default=0.4,
        help="IoU threshold (default: 0.4).",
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

    if not args.model.exists():
        raise FileNotFoundError(f"Model not found: {args.model}")
    if not args.image.exists():
        raise FileNotFoundError(f"Image not found: {args.image}")

    model = YOLO(str(args.model))
    frame = cv2.imread(str(args.image))
    if frame is None:
        raise RuntimeError(f"Failed to read image: {args.image}")

    # Map indices to names based on the trained ordering.
    id_to_name = {0: args.names[0], 1: args.names[1], 2: args.names[2]}

    score_threshold = float(args.conf)
    results = model.predict(frame, conf=score_threshold, iou=args.iou, imgsz=args.imgsz, verbose=False)

    gesture = stop_sign = traffic_cone = False
    print(f"Model: {args.model}")
    print(f"Image: {args.image}")
    print("Detections:")

    for result in results:
        for box in result.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            name = id_to_name.get(cls, f"class_{cls}")
            x1, y1, x2, y2 = box.xyxy[0].tolist()
            print(f"  - {name:12s} conf={conf:.2f} bbox=[{x1:.1f}, {y1:.1f}, {x2:.1f}, {y2:.1f}]")
            if conf >= score_threshold:
                if name == args.names[0]:
                    gesture = True
                elif name == args.names[1]:
                    stop_sign = True
                elif name == args.names[2]:
                    traffic_cone = True

    hazard = stop_sign or traffic_cone
    print("\nSignals:")
    print(f"  gesture      : {gesture}")
    print(f"  stop_sign    : {stop_sign}")
    print(f"  traffic_cone : {traffic_cone}")
    print(f"  hazard_stop  : {hazard}")


if __name__ == "__main__":
    main()
