import rclpy
from rclpy.node import Node
from sensor_msgs.msg import NavSatFix
from septentrio_gnss_driver.msg import INSNavGeod
from pacmod2_msgs.msg import PositionWithSpeed, VehicleSpeedRpt, GlobalCmd, SystemCmdFloat, SystemCmdInt
from std_msgs.msg import Bool
from vision_msgs.msg import Detection2DArray
import numpy as np
import math
import pymap3d as pm
import time

# Import both waypoint lists
from .back_up.waypoints_list import WayPoints as NormalWayPoints
# Assuming the class inside waypoints_list_parking.py is also named WayPoints or similar.
# We alias it to avoid conflict.
try:
    from .waypoints_list_parking import WayPoints as ParkingWayPoints
except ImportError:
    # Fallback if file not found locally during testing, though strictly required by prompt
    print("Warning: waypoints_list_parking.py not found.")
    class ParkingWayPoints:
        pos_list = []

class LaneFollowingNode(Node):
    def __init__(self):
        super().__init__('lane_following_node')

        # Parameters
        self.declare_parameter('rate_hz', 20)
        self.declare_parameter('look_ahead', 2.0)
        self.declare_parameter('wheelbase', 2.57) 
        self.declare_parameter('desired_speed', 3.0) 
        self.declare_parameter('max_steering_angle', 45.0) 
        self.declare_parameter('stop_sign_class', 'stop sign')
        self.declare_parameter('cone_class', 'traffic cone')
        self.declare_parameter('stop_duration', 5.0)
        self.declare_parameter('startup_wait_duration', 6.0)  

        self.rate_hz = self.get_parameter('rate_hz').value
        self.look_ahead = self.get_parameter('look_ahead').value
        self.wheelbase = self.get_parameter('wheelbase').value
        self.desired_speed = self.get_parameter('desired_speed').value
        self.max_steering_angle = self.get_parameter('max_steering_angle').value
        self.stop_sign_class = self.get_parameter('stop_sign_class').value
        self.cone_class = self.get_parameter('cone_class').value
        self.stop_duration = self.get_parameter('stop_duration').value
        self.startup_wait_duration = self.get_parameter('startup_wait_duration').value

        # GNSS Origin
        self.olat = 40.0927422
        self.olon = -88.2359639

        # State
        self.lat = 0.0
        self.lon = 0.0
        self.heading = 0.0
        self.speed = 0.0
        self.pacmod_enable = False
        
        # --- PATH INITIALIZATION (Single instance - removed duplicate) ---
        # 1. Process Normal Waypoints
        raw_normal_points = NormalWayPoints().pos_list 
        self.normal_path_points = []
        for pt in raw_normal_points:
            # pt[0] is Lat, pt[1] is Lon
            x, y = self.wps_to_local_xy(pt[1], pt[0]) 
            self.normal_path_points.append([x, y])

        # 2. Process Parking Waypoints
        raw_parking_points = ParkingWayPoints().pos_list
        self.parking_path_points = []
        for pt in raw_parking_points:
            x, y = self.wps_to_local_xy(pt[1], pt[0])
            self.parking_path_points.append([x, y])
            
        self.get_logger().info(f"Loaded {len(self.normal_path_points)} Normal WPs and {len(self.parking_path_points)} Parking WPs.")

        # Set default active path (will be set after startup phase)
        self.path_points = self.normal_path_points
        self.wp_size = len(self.path_points)
        self.is_parking_mode = False  # Flag to track current state
        
        # --- STARTUP STATE MACHINE ---
        self.startup_time = None  # Will be set when pacmod is first enabled
        self.startup_phase_complete = False  # Flag to track if startup wait is done
        self.gesture_detected_during_startup = False  # Flag to track gesture detection
        
        # Separate timers for stop sign/cone detection vs gesture detection
        self.last_stop_detection_time = 0.0  # For stop signs and cones only
        self.last_gesture_detection_time = 0.0  # For gesture detection (class 0)

        # Waypoint tracking - persistence to prevent jumping
        self.last_goal_idx = 0

        self.kp_speed = 0.4 
        self.ki_speed = 0.01 # Small integral to close the gap
        self.kd_speed = 0.0  # Set to 0.0 to reduce jitter
        self.prev_speed_error = 0.0
        self.integral_speed_error = 0.0
        self.prev_throttle = 0.0 # For slew rate limiting
        
        # Steering Rate Limiter
        self.prev_steer_cmd = 0.0
        self.max_steer_change = 0.3
        
        # Stanley Controller Gains
        self.k_cte = 0.5      
        self.k_soft = 0.5     
        self.stanley_weight = 0.18

        # --- PERFORMANCE METRICS TRACKING ---
        self.metrics_enabled = True  # Set to False to disable metrics
        self.metrics_start_time = None
        self.cte_history = []  # Cross-track error samples
        self.heading_error_history = []  # Heading error samples
        self.steering_history = []  # Steering command samples
        self.speed_history = []  # Vehicle speed samples
        self.throttle_history = []  # Throttle command samples
        self.position_history = []  # (x, y) position samples
        self.waypoint_history = []  # Target waypoint indices
        self.timestamp_history = []  # Timestamps for each sample
        self.metrics_saved = False  # Flag to prevent duplicate saves

        # Subscriptions
        self.create_subscription(NavSatFix, '/navsatfix', self.gnss_callback, 10)
        self.create_subscription(INSNavGeod, '/insnavgeod', self.ins_callback, 10)
        self.create_subscription(VehicleSpeedRpt, '/pacmod/vehicle_speed_rpt', self.speed_callback, 10)
        self.create_subscription(Bool, '/pacmod/enabled', self.enable_callback, 10)
        self.create_subscription(Detection2DArray, '/gem_e4/detections', self.detection_callback, 10)

        # Publishers
        self.steer_pub = self.create_publisher(PositionWithSpeed, '/pacmod/steering_cmd', 10)
        self.accel_pub = self.create_publisher(SystemCmdFloat, '/pacmod/accel_cmd', 10)
        self.brake_pub = self.create_publisher(SystemCmdFloat, '/pacmod/brake_cmd', 10)
        self.global_pub = self.create_publisher(GlobalCmd, '/pacmod/global_cmd', 10)
        self.gear_pub = self.create_publisher(SystemCmdInt, '/pacmod/shift_cmd', 10)
        self.turn_pub = self.create_publisher(SystemCmdInt, '/pacmod/turn_cmd', 10)

        # Timer
        self.timer = self.create_timer(1.0 / self.rate_hz, self.control_loop)

        self.get_logger().info("Lane Following Node Initialized")

    def gnss_callback(self, msg):
        self.lat = msg.latitude
        self.lon = msg.longitude

    def ins_callback(self, msg):
        self.heading = msg.heading

    def speed_callback(self, msg):
        self.speed = msg.vehicle_speed

    def enable_callback(self, msg):
        self.pacmod_enable = msg.data

    def detection_callback(self, msg):
        for detection in msg.detections:
            for result in detection.results:
                class_id = result.hypothesis.class_id
                
                # Stop Sign / Cone Logic - uses separate timer that triggers stopping
                if class_id == self.stop_sign_class or class_id == self.cone_class:
                    self.last_stop_detection_time = time.time()
                    self.get_logger().info(f"Detected {class_id}!", throttle_duration_sec=1.0)
                
                # Classes 1 and 2 also trigger stopping (if needed)
                if class_id == '1' or class_id == '2':
                    self.last_stop_detection_time = time.time()

                # --- GESTURE 0 FOR PARKING (Only during startup phase) ---
                if class_id == '0':
                    # Only process gesture during startup wait phase
                    if not self.startup_phase_complete and not self.gesture_detected_during_startup:
                        self.get_logger().warn("GESTURE 0 DETECTED during startup: Will switch to Parking Mode!")
                        self.gesture_detected_during_startup = True
                        self.last_gesture_detection_time = time.time()
                    elif self.startup_phase_complete:
                        # After startup, gesture 0 is ignored (or you can add different behavior)
                        self.get_logger().debug("Gesture 0 detected but startup phase is complete.", throttle_duration_sec=2.0)

    def heading_to_yaw(self, heading):
        return np.radians(90 - heading) if heading < 270 else np.radians(450 - heading)

    def wps_to_local_xy(self, lon, lat):
        x, y, _ = pm.geodetic2enu(lat, lon, 0, self.olat, self.olon, 0)
        return x, y

    def dist(self, p1, p2):
        return math.hypot(p1[0] - p2[0], p1[1] - p2[1])
    
    def calculate_cross_track_error(self, curr_x, curr_y, curr_yaw, closest_idx):
        # Determine valid indices
        idx1 = max(0, closest_idx - 1)
        idx2 = min(self.wp_size - 1, closest_idx + 1)
        
        p1 = self.path_points[idx1]
        p2 = self.path_points[idx2]
        
        path_dx = p2[0] - p1[0]
        path_dy = p2[1] - p1[1]
        path_len = math.hypot(path_dx, path_dy)
        
        if path_len < 0.001:
            return 0.0
        
        path_dx /= path_len
        path_dy /= path_len
        
        closest_wp = self.path_points[closest_idx]
        veh_dx = curr_x - closest_wp[0]
        veh_dy = curr_y - closest_wp[1]
        
        cte = path_dx * veh_dy - path_dy * veh_dx
        
        return cte

    def front2steer(self, f_angle):
        f_angle = max(min(f_angle, 35), -35)
        angle = abs(f_angle)
        steer_angle = -0.1084 * angle ** 2 + 21.775 * angle
        return round(steer_angle if f_angle >= 0 else -steer_angle, 2)

    def control_loop(self):
        if not self.pacmod_enable:
            self.get_logger().info("Waiting for Pacmod Enable...", throttle_duration_sec=2.0)
            cmd = GlobalCmd()
            cmd.enable = True
            cmd.clear_override = True
            self.global_pub.publish(cmd)
            gear = SystemCmdInt()
            gear.command = 3 # FORWARD
            self.gear_pub.publish(gear)
            
            self.integral_speed_error = 0.0
            self.prev_throttle = 0.0
            self.prev_steer_cmd = 0.0
            return

        # --- STARTUP PHASE STATE MACHINE ---
        # Initialize startup timer when pacmod is first enabled
        if self.startup_time is None:
            self.startup_time = time.time()
            self.get_logger().info(f"Starting {self.startup_wait_duration}s startup wait. Waiting for gesture...")
        
        # Check if we're still in startup phase
        elapsed_startup = time.time() - self.startup_time
        
        if not self.startup_phase_complete:
            remaining_time = self.startup_wait_duration - elapsed_startup
            
            if elapsed_startup < self.startup_wait_duration:
                # Still waiting - keep vehicle stopped and check for gestures
                self.get_logger().info(f"STARTUP WAIT: {remaining_time:.1f}s remaining. Gesture detected: {self.gesture_detected_during_startup}", 
                                       throttle_duration_sec=1.0)
                
                # Keep vehicle stopped during startup
                brake_msg = SystemCmdFloat()
                brake_msg.command = 0.3
                self.brake_pub.publish(brake_msg)
                accel_msg = SystemCmdFloat()
                accel_msg.command = 0.0
                self.accel_pub.publish(accel_msg)
                
                # Publish global command to keep system active
                global_cmd = GlobalCmd()
                global_cmd.enable = True
                global_cmd.clear_override = True
                self.global_pub.publish(global_cmd)
                return
            else:
                # Startup phase complete - decide which path to use
                self.startup_phase_complete = True
                
                if self.gesture_detected_during_startup:
                    # Switch to parking mode
                    self.get_logger().warn("STARTUP COMPLETE: Gesture was detected - SWITCHING TO PARKING MODE!")
                    self.path_points = self.parking_path_points
                    self.wp_size = len(self.path_points)
                    self.last_goal_idx = 0
                    self.is_parking_mode = True
                else:
                    # Continue with normal lane following
                    self.get_logger().info("STARTUP COMPLETE: No gesture detected - Continuing with NORMAL lane following.")
                    self.path_points = self.normal_path_points
                    self.wp_size = len(self.path_points)
                    self.is_parking_mode = False

        
        # Check for stop sign/cone detection (uses separate timer)
        if time.time() - self.last_stop_detection_time < self.stop_duration:
            self.get_logger().info("STOPPING: Obstacle Detected!", throttle_duration_sec=0.5)
            brake_msg = SystemCmdFloat()
            brake_msg.command = 0.5
            self.brake_pub.publish(brake_msg)
            accel_msg = SystemCmdFloat()
            accel_msg.command = 0.0
            self.accel_pub.publish(accel_msg)
            return

        # 1. Get State
        curr_x, curr_y = self.wps_to_local_xy(self.lon, self.lat)
        curr_yaw = self.heading_to_yaw(self.heading)

        # 2. Find Target Point
        curr_pos = (curr_x, curr_y)
        
        search_start = max(0, self.last_goal_idx - 5)
        min_dist = float('inf')
        closest_idx = search_start
        
        # Guard against index out of bounds if path changed drastically
        if search_start >= self.wp_size:
            search_start = 0
            closest_idx = 0

        for i in range(search_start, self.wp_size):
            d = self.dist(self.path_points[i], curr_pos)
            if d < min_dist:
                min_dist = d
                closest_idx = i
            elif d > min_dist + 5.0:
                break
        
        goal_idx = closest_idx
        for i in range(closest_idx, self.wp_size):
            d = self.dist(self.path_points[i], curr_pos)
            if d > self.look_ahead:
                goal_idx = i
                break
        else:
            goal_idx = self.wp_size - 1
        
        self.last_goal_idx = max(self.last_goal_idx, goal_idx)
        goal_idx = self.last_goal_idx
        
        if goal_idx >= self.wp_size - 1 and min_dist < 2.0:
            self.get_logger().info("DESTINATION REACHED! Stopping vehicle.")
            # Save and report metrics before stopping
            if self.metrics_enabled and not self.metrics_saved:
                self.save_metrics()
                self.print_metrics_summary()
                self.metrics_saved = True
            brake_msg = SystemCmdFloat()
            brake_msg.command = 0.5
            self.brake_pub.publish(brake_msg)
            accel_msg = SystemCmdFloat()
            accel_msg.command = 0.0
            self.accel_pub.publish(accel_msg)
            return
        
        target_wp = self.path_points[goal_idx]
        target_x, target_y = target_wp[0], target_wp[1]

        # 3. Calculate Steering
        alpha = math.atan2(target_y - curr_y, target_x - curr_x) - curr_yaw
        alpha = math.atan2(math.sin(alpha), math.cos(alpha)) 

        ld = self.dist((target_x, target_y), (curr_x, curr_y))
        if ld < 0.5: 
            ld = 0.5 

        delta_pp = math.atan2(2 * self.wheelbase * math.sin(alpha), ld)
        
        cte = self.calculate_cross_track_error(curr_x, curr_y, curr_yaw, closest_idx)
        
        speed_term = max(self.speed, 0.1) + self.k_soft
        delta_stanley = math.atan2(self.k_cte * cte, speed_term)
        
        delta_combined = (1.0 - self.stanley_weight) * delta_pp + self.stanley_weight * delta_stanley
        
        delta_deg = math.degrees(delta_combined)
        steer_cmd_val = self.front2steer(delta_deg)
        steer_cmd_rad = math.radians(steer_cmd_val)

        if steer_cmd_rad > self.prev_steer_cmd + self.max_steer_change:
            filtered_steer = self.prev_steer_cmd + self.max_steer_change
        elif steer_cmd_rad < self.prev_steer_cmd - self.max_steer_change:
            filtered_steer = self.prev_steer_cmd - self.max_steer_change
        else:
            filtered_steer = steer_cmd_rad 
        
        self.prev_steer_cmd = filtered_steer

        steer_msg = PositionWithSpeed()
        steer_msg.angular_position = filtered_steer
        steer_msg.angular_velocity_limit = 5.0
        self.steer_pub.publish(steer_msg)

        # --- COLLECT METRICS ---
        if self.metrics_enabled:
            # Start metrics timer on first sample
            if self.metrics_start_time is None:
                self.metrics_start_time = time.time()
            
            # Calculate heading error
            path_heading = math.atan2(target_y - curr_y, target_x - curr_x)
            heading_error = abs(math.atan2(math.sin(curr_yaw - path_heading), 
                                           math.cos(curr_yaw - path_heading)))
            
            # Record all metrics
            self.cte_history.append(cte)
            self.heading_error_history.append(heading_error)
            self.steering_history.append(filtered_steer)
            self.speed_history.append(self.speed)
            self.position_history.append((curr_x, curr_y))
            self.waypoint_history.append(goal_idx)
            self.timestamp_history.append(time.time() - self.metrics_start_time)

        # 4. Speed Control
        error = self.desired_speed - self.speed
        dt = 1.0 / self.rate_hz
        
        if abs(error) < 1.0: 
            self.integral_speed_error += error * dt
        
        self.integral_speed_error = max(-2.0, min(self.integral_speed_error, 2.0))

        feed_forward = 0.15 if self.desired_speed > 0 else 0.0
        throttle = feed_forward + (self.kp_speed * error) + (self.ki_speed * self.integral_speed_error)
        throttle = max(0.0, min(throttle, 0.45)) 

        max_change = 0.05
        if throttle > self.prev_throttle + max_change:
            throttle = self.prev_throttle + max_change
        elif throttle < self.prev_throttle - max_change:
            throttle = self.prev_throttle - max_change
        
        self.prev_throttle = throttle

        accel_msg = SystemCmdFloat()
        accel_msg.command = throttle
        self.accel_pub.publish(accel_msg)

        brake_msg = SystemCmdFloat()
        brake_msg.command = 0.0
        self.brake_pub.publish(brake_msg)

        global_cmd = GlobalCmd()
        global_cmd.enable = True
        global_cmd.clear_override = True
        self.global_pub.publish(global_cmd)

        path_type = "PARKING" if self.is_parking_mode else "NORMAL"
        self.get_logger().info(f"[{path_type}] Tgt:{goal_idx} Steer:{math.degrees(filtered_steer):.2f} Thr:{throttle:.2f}")
        
        # Also collect throttle for metrics
        if self.metrics_enabled:
            self.throttle_history.append(throttle)

    def save_metrics(self):
        """Save metrics data to a JSON file for later analysis."""
        import json
        import os
        from datetime import datetime
        
        # Create metrics directory if it doesn't exist
        metrics_dir = os.path.expanduser('~/lane_following_metrics')
        os.makedirs(metrics_dir, exist_ok=True)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        path_type = 'parking' if self.is_parking_mode else 'normal'
        filename = f'metrics_{path_type}_{timestamp}.json'
        filepath = os.path.join(metrics_dir, filename)
        
        # Prepare data
        metrics_data = {
            'path_type': path_type,
            'timestamp': timestamp,
            'total_duration_s': self.timestamp_history[-1] if self.timestamp_history else 0,
            'num_samples': len(self.cte_history),
            'sample_rate_hz': self.rate_hz,
            'cte': self.cte_history,
            'heading_error': self.heading_error_history,
            'steering': self.steering_history,
            'speed': self.speed_history,
            'throttle': self.throttle_history,
            'position_x': [p[0] for p in self.position_history],
            'position_y': [p[1] for p in self.position_history],
            'waypoint_idx': self.waypoint_history,
            'timestamps': self.timestamp_history,
            'path_x': [p[0] for p in self.path_points],
            'path_y': [p[1] for p in self.path_points],
        }
        
        with open(filepath, 'w') as f:
            json.dump(metrics_data, f, indent=2)
        
        self.get_logger().info(f"Metrics saved to: {filepath}")
        return filepath

    def print_metrics_summary(self):
        """Print a summary of performance metrics to the console."""
        if not self.cte_history:
            self.get_logger().warn("No metrics data collected!")
            return
        
        cte_arr = np.array(self.cte_history)
        heading_arr = np.array(self.heading_error_history)
        speed_arr = np.array(self.speed_history)
        steer_arr = np.array(self.steering_history)
        
        total_time = self.timestamp_history[-1] if self.timestamp_history else 0
        
        self.get_logger().info("="*60)
        self.get_logger().info("        LANE FOLLOWING PERFORMANCE METRICS")
        self.get_logger().info("="*60)
        path_type = "PARKING" if self.is_parking_mode else "NORMAL"
        self.get_logger().info(f"Path Type: {path_type}")
        self.get_logger().info(f"Total Duration: {total_time:.2f} seconds")
        self.get_logger().info(f"Samples Collected: {len(self.cte_history)}")
        self.get_logger().info("-"*60)
        self.get_logger().info("CROSS-TRACK ERROR (CTE):")
        self.get_logger().info(f"  Mean CTE:     {np.mean(np.abs(cte_arr)):.4f} m")
        self.get_logger().info(f"  Max CTE:      {np.max(np.abs(cte_arr)):.4f} m")
        self.get_logger().info(f"  RMS CTE:      {np.sqrt(np.mean(cte_arr**2)):.4f} m")
        self.get_logger().info(f"  Std CTE:      {np.std(cte_arr):.4f} m")
        self.get_logger().info("-"*60)
        self.get_logger().info("HEADING ERROR:")
        self.get_logger().info(f"  Mean Heading Error: {np.degrees(np.mean(heading_arr)):.2f} deg")
        self.get_logger().info(f"  Max Heading Error:  {np.degrees(np.max(heading_arr)):.2f} deg")
        self.get_logger().info("-"*60)
        self.get_logger().info("SPEED:")
        self.get_logger().info(f"  Mean Speed:   {np.mean(speed_arr):.2f} m/s")
        self.get_logger().info(f"  Min Speed:    {np.min(speed_arr):.2f} m/s")
        self.get_logger().info(f"  Max Speed:    {np.max(speed_arr):.2f} m/s")
        self.get_logger().info("-"*60)
        self.get_logger().info("STEERING SMOOTHNESS:")
        self.get_logger().info(f"  Steering Std Dev: {np.std(steer_arr):.4f} rad")
        steer_changes = np.diff(steer_arr)
        self.get_logger().info(f"  Mean Steer Rate:  {np.mean(np.abs(steer_changes)) * self.rate_hz:.4f} rad/s")
        self.get_logger().info("="*60)

def main(args=None):
    rclpy.init(args=args)
    node = LaneFollowingNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()