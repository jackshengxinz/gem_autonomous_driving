#!/usr/bin/env python3
"""
Test script to verify ZED camera connection and image reception
"""

import sys
import argparse
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import time


class ZEDCameraTest(Node):
    """Test node for ZED camera."""
    
    def __init__(self, camera_topic='/zed_node/rgb_raw/image'):
        super().__init__('zed_camera_test')
        
        self.camera_topic = camera_topic
        self.bridge = CvBridge()
        self.frame_count = 0
        self.start_time = time.time()
        self.last_frame_time = None
        
        # Subscribe to camera
        self.subscription = self.create_subscription(
            Image,
            camera_topic,
            self.image_callback,
            10
        )
        
        self.get_logger().info("="*70)
        self.get_logger().info("ZED Camera Test Node Started")
        self.get_logger().info("="*70)
        self.get_logger().info(f"Waiting for images from: {camera_topic}")
        self.get_logger().info("Press 'q' to quit, 's' to save frame")
        self.get_logger().info("="*70)
    
    def image_callback(self, msg):
        """Callback for image messages."""
        try:
            # Convert ROS Image to OpenCV
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
            
            self.frame_count += 1
            current_time = time.time()
            
            # Calculate FPS
            if self.last_frame_time is not None:
                frame_time = current_time - self.last_frame_time
                fps = 1.0 / frame_time if frame_time > 0 else 0.0
            else:
                fps = 0.0
            
            self.last_frame_time = current_time
            
            # Get image info
            height, width, channels = frame.shape
            
            # Log info every 30 frames
            if self.frame_count == 1:
                self.get_logger().info(f"✓ First frame received!")
                self.get_logger().info(f"  Resolution: {width}x{height}")
                self.get_logger().info(f"  Channels: {channels}")
                self.get_logger().info(f"  Encoding: {msg.encoding}")
            
            if self.frame_count % 30 == 0:
                elapsed = current_time - self.start_time
                avg_fps = self.frame_count / elapsed
                self.get_logger().info(
                    f"Frame {self.frame_count}: "
                    f"Current FPS: {fps:.1f}, "
                    f"Average FPS: {avg_fps:.1f}"
                )
            
            # Draw info overlay
            overlay = frame.copy()
            cv2.rectangle(overlay, (10, 10), (400, 150), (0, 0, 0), -1)
            cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
            
            info_lines = [
                f"ZED Camera Test",
                f"Resolution: {width}x{height}",
                f"Frame: {self.frame_count}",
                f"FPS: {fps:.1f}",
            ]
            
            y = 35
            for line in info_lines:
                cv2.putText(
                    frame, line, (20, y),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6,
                    (0, 255, 0), 2
                )
                y += 30
            
            # Display frame
            cv2.imshow('ZED Camera Test', frame)
            
            # Handle keyboard input
            key = cv2.waitKey(1) & 0xFF
            if key == ord('q'):
                self.get_logger().info("Quit requested by user")
                rclpy.shutdown()
            elif key == ord('s'):
                filename = f"zed_test_frame_{self.frame_count}.jpg"
                cv2.imwrite(filename, frame)
                self.get_logger().info(f"Frame saved: {filename}")
        
        except Exception as e:
            self.get_logger().error(f"Error processing image: {str(e)}")


def main(args=None):
    # Parse arguments
    parser = argparse.ArgumentParser(description='Test ZED camera connection')
    parser.add_argument('--topic', type=str, default='/zed/zed_node/rgb_raw/image_raw_color',
                       help='Camera topic to subscribe to')
    parsed_args = parser.parse_args()
    
    print("\n" + "="*70)
    print("ZED Camera Connection Test")
    print("="*70)
    print(f"\nThis script will test the connection to your camera.")
    print(f"Subscribing to: {parsed_args.topic}")
    print("\nMake sure the camera node is running first!")
    print("Run: ros2 launch zed_wrapper zed.launch.py")
    print("="*70 + "\n")
    
    rclpy.init(args=args)
    node = None
    
    try:
        node = ZEDCameraTest(parsed_args.topic)
        
        # Add timeout check
        print("Waiting for first frame (timeout: 10 seconds)...")
        timeout = time.time() + 10
        
        while rclpy.ok() and node.frame_count == 0 and time.time() < timeout:
            rclpy.spin_once(node, timeout_sec=0.1)
        
        if node.frame_count == 0:
            print("\n" + "="*70)
            print("⚠ WARNING: No frames received after 10 seconds!")
            print("="*70)
            print("\nTroubleshooting:")
            print("1. Check if camera node is running:")
            print("   ros2 node list | grep zed")
            print("\n2. Check if topic exists:")
            print("   ros2 topic list | grep image")
            print("\n3. Find the correct topic:")
            print("   ./find_camera_topic.sh")
            print("\n4. Check topic is publishing:")
            print(f"   ros2 topic hz {parsed_args.topic}")
            print("="*70)
            return
        
        # Continue spinning normally
        rclpy.spin(node)
        
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
    except Exception as e:
        print(f"\nError: {str(e)}")
        import traceback
        traceback.print_exc()
    finally:
        # Proper cleanup
        cv2.destroyAllWindows()
        
        if node is not None:
            elapsed = time.time() - node.start_time
            print("\n" + "="*70)
            print("Test Summary")
            print("="*70)
            print(f"Total frames received: {node.frame_count}")
            print(f"Test duration: {elapsed:.1f} seconds")
            if node.frame_count > 0:
                print(f"Average FPS: {node.frame_count / elapsed:.2f}")
                print("\n✓ Camera is working correctly!")
            else:
                print("\n✗ No frames received from camera")
                print("\nTroubleshooting:")
                print("  1. Run: ./find_camera_topic.sh")
                print("  2. Check if ZED node is running:")
                print("     ros2 node list | grep zed")
                print("  3. Check if topic exists:")
                print("     ros2 topic list | grep image")
                print("  4. Try launching ZED node:")
                print("     ros2 launch zed_wrapper zed.launch.py")
            print("="*70 + "\n")
            
            # Cleanup node
            try:
                node.destroy_node()
            except:
                pass
        
        # Shutdown ROS2
        try:
            if rclpy.ok():
                rclpy.shutdown()
        except:
            pass


if __name__ == '__main__':
    main()