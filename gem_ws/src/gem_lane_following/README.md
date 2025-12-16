# GEM Lane Following

This package implements a pure pursuit lane following controller for the GEM car.

## Prerequisites

- ROS 2 (Humble recommended)
- `gem_ws` workspace (for `pacmod2_msgs`, `septentrio_gnss_driver`)
- `lane_following_ws` workspace (this package)

## Build

### 1. Build Base Workspace (gem_ws)
If you haven't built `gem_ws` yet:
```bash
cd c:\Users\gaoji\ECE484_final_project\gem_ws
colcon build --merge-install
```

### 2. Build Lane Following Workspace
```bash
cd c:\Users\gaoji\ECE484_final_project\lane_following_ws
colcon build --merge-install
```

## Launch

### 1. Source Environments

**Linux (Car)**:
```bash
# Source gem_ws
source ~/ECE484_final_project/gem_ws/install/setup.bash

# Source lane_following_ws
source ~/ECE484_final_project/lane_following_ws/install/setup.bash
```


### 2. Run the Node

```bash
ros2 launch gem_lane_following run_lane_following.launch.py
```

    **Parameters**:
    - `desired_speed`: Target speed in m/s (default: 1.5)
    - `look_ahead`: Lookahead distance in meters (default: 5.0)
    - `wheelbase`: Vehicle wheelbase in meters (default: 2.57)

## Debugging

### 1. Check Topics
Verify that the node is receiving data and publishing commands.

- **Inputs**:
    ```bash
    ros2 topic echo /navsatfix
    ros2 topic echo /pacmod/vehicle_speed_rpt
    ```
- **Outputs**:
    ```bash
    ros2 topic echo /pacmod/steering_cmd
    ros2 topic echo /pacmod/accel_cmd
    ```

### 2. Logs
The node prints status information to the console (steering angle, throttle, error).
To see more verbose logs (if enabled), use:
```bash
ros2 launch gem_lane_following run_lane_following.launch.py --ros-args --log-level debug
```

### 3. Common Issues
- **Car not moving**:
    - Check if `pacmod` is enabled (`/pacmod/enabled` should be true).
    - Check if the gear is in Forward (`/pacmod/shift_cmd`).
    - Verify `desired_speed` is > 0.
- **Steering erratic**:
    - Check `look_ahead` distance. Larger values provide smoother but less accurate tracking.
    - Verify GNSS accuracy (`/navsatfix`).

## YOLO Integration

To enable stop sign and traffic cone detection, you must run the YOLO node alongside the lane following node.

1.  **Run YOLO Node**:
    Open a new terminal, source `gem_ws`, and run:
    ```bash
    cd c:\Users\gaoji\ECE484_final_project\yolo\ECE484_YoloV8\gem_e4_deployment
    python gem_e4_yolo_ros2.py --model ../best.pt
    ```

2.  **Lane Following Parameters**:
    The node has new parameters for detection:
    - `stop_sign_class`: Class name for stop signs (default: 'stop sign')
    - `cone_class`: Class name for traffic cones (default: 'traffic cone')
    - `stop_duration`: Seconds to stop after detection (default: 5.0)

### Debugging YOLO Integration

1.  **Verify Detections**:
    Check if the YOLO node is publishing detections:
    ```bash
    ros2 topic echo /gem_e4/detections
    ```
    You should see `vision_msgs/Detection2DArray` messages. Check the `class_id` field in the results.

2.  **Check Logs**:
    When an object is detected, the lane following node will print:
    ```
    [INFO] [lane_following_node]: Detected stop sign!
    [INFO] [lane_following_node]: STOPPING: Obstacle Detected!
    ```

3.  **Troubleshooting**:
    - **Not stopping?**:
        - Check if the `class_id` in `/gem_e4/detections` matches the `stop_sign_class` parameter.
        - If your model uses different names (e.g., "StopSign" vs "stop sign"), update the parameter in the launch file.
