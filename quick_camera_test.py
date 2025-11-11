"""
Quick and simple camera test script for YOLO model.
No command-line arguments needed - just run it!
"""

import os
# Fix for OpenMP duplicate library warning
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'

import cv2
import time
from ultralytics import YOLO


# Configuration
MODEL_PATH = "best.pt"  # Change this to your model path
CAMERA_ID = 0  # Default camera
CONFIDENCE_THRESHOLD = 0.25


def main():
    print("Loading YOLO model...")
    model = YOLO(MODEL_PATH)
    
    print("Opening camera...")
    cap = cv2.VideoCapture(CAMERA_ID)
    
    if not cap.isOpened():
        print(f"Error: Cannot open camera {CAMERA_ID}")
        return
    
    print("\n" + "="*50)
    print("Camera opened successfully!")
    print("Press 'q' to quit")
    print("="*50 + "\n")
    
    frame_count = 0
    start_time = time.time()
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        # Run inference
        results = model.predict(frame, conf=CONFIDENCE_THRESHOLD, verbose=False)
        
        # Draw results
        annotated_frame = results[0].plot()
        
        # Calculate and display FPS
        frame_count += 1
        elapsed = time.time() - start_time
        fps = frame_count / elapsed if elapsed > 0 else 0
        
        cv2.putText(
            annotated_frame,
            f"FPS: {fps:.1f}",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0),
            2
        )
        
        # Show frame
        cv2.imshow('YOLO Camera Test', annotated_frame)
        
        # Quit on 'q'
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    
    # Print statistics
    print(f"\nTotal frames: {frame_count}")
    print(f"Average FPS: {fps:.2f}")


if __name__ == "__main__":
    main()

