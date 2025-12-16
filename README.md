# 🚗 GEM Autonomous Driving System

**Path Tracking + YOLO Detection for Polaris GEM E2/E4 Vehicles**

A complete autonomous driving system integrating real-time object detection with path tracking control, built on ROS2 for the Polaris GEM electric vehicles at UIUC.

---

## 🎯 Overview

This system enables autonomous navigation by combining:
- **YOLOv11 Object Detection** - Real-time detection of traffic signs, cones, and hand gestures
- **Pure Pursuit Path Tracking** - GNSS-based waypoint following with PID speed control
- **ROS2 Integration** - Full sensor suite support (ZED camera, LiDAR, GNSS, radar)

```
┌─────────────────────────────────────────────────────────────────┐
│                    SYSTEM ARCHITECTURE                          │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│   ┌──────────┐    ┌──────────────┐    ┌──────────────────┐     │
│   │  Camera  │───▶│ YOLO Detector│───▶│ Detection Topics │     │
│   │  (ZED2)  │    │  (YOLOv11)   │    │ /gem_e4/detections│     │
│   └──────────┘    └──────────────┘    └──────────────────┘     │
│                                                                 │
│   ┌──────────┐    ┌──────────────┐    ┌──────────────────┐     │
│   │   GNSS   │───▶│ Pure Pursuit │───▶│  Vehicle Control │     │
│   │(Septentrio)   │  Controller  │    │  (PACMod DBW)    │     │
│   └──────────┘    └──────────────┘    └──────────────────┘     │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```
.
├── gem_ws/                          # ROS2 Workspace
│   └── src/
│       ├── basic_launch/            # Launch files & sensor configs
│       │   ├── config/e4/           # GEM E4 sensor configurations
│       │   └── launch/              # ROS2 launch files
│       ├── hardware_drivers/        # Sensor drivers
│       │   ├── 3rd_drivers/         # ZED, Ouster, GNSS, radar
│       │   └── as_drivers/          # PACMod drive-by-wire
│       ├── vehicle_drivers/
│       │   ├── gem_gnss_control/    # Pure pursuit controller
│       │   └── gem_visualization/   # RViz & vehicle model
│       └── utilities/               # Helper scripts
│
├── gem_e4_deployment/               # YOLO Detection Module
│   ├── gem_e4_yolo_ros2.py         # ROS2 detection node
│   ├── gem_e4_config.json          # Detection configuration
│   └── scripts/                     # Deployment scripts
│
├── saved_models/                    # Trained YOLO models
│   └── multi_class_detector_best.pt
│
├── scripts/                         # Training & inference tools
│   ├── train_combined_detector.py
│   └── run_inference.py
│
├── tools/                           # Dataset utilities
│   ├── merge_datasets.py
│   └── convert_pascal_voc_to_yolo.py
│
└── ultralytics/                     # YOLO framework
```

---

## 🚀 Quick Start

### Prerequisites

- Ubuntu 22.04 with ROS2 Humble
- Python 3.10+
- NVIDIA GPU with CUDA 11.8+
- Polaris GEM E4 vehicle (or simulation)

### 1. Build the Workspace

```bash
cd gem_ws
colcon build --symlink-install
source install/setup.bash
```

### 2. Launch Sensors

```bash
# Initialize all sensors
ros2 launch basic_launch sensor_init.launch.py

# Or launch individually:
ros2 launch basic_launch perception/zed_camera.launch.py
ros2 launch basic_launch gnss.launch.py
```

### 3. Run YOLO Detection

```bash
python gem_e4_deployment/gem_e4_yolo_ros2.py \
    --model saved_models/multi_class_detector_best.pt \
    --camera-topic /zed/zed_node/rgb/image_rect_color \
    --conf 0.5
```

### 4. Start Path Tracking

```bash
ros2 run gem_gnss_control pure_pursuit
```

---

## 🎯 Detection Classes

The YOLO model detects:

| Class | Description | Use Case |
|-------|-------------|----------|
| `stop_sign` | Stop signs | Intersection control |
| `traffic_cone` | Orange cones | Obstacle avoidance |
| `peace` | Peace hand gesture | Human interaction |
| `peace_inverted` | Inverted peace | Alternative commands |

---

## 🔧 Configuration

### Pure Pursuit Parameters

Edit `gem_ws/src/vehicle_drivers/gem_gnss_control/config/e4_pp.yaml`:

```yaml
rate_hz: 20
look_ahead: 5.0          # Look-ahead distance (m)
wheelbase: 2.57          # Vehicle wheelbase (m)
desired_speed: 2.0       # Target speed (m/s)
max_acceleration: 0.5    # Max throttle (m/s²)

pid:
  kp: 0.6
  ki: 0.0
  kd: 0.1
```

### YOLO Detection Parameters

```bash
python gem_e4_yolo_ros2.py \
    --conf 0.5           # Confidence threshold
    --iou 0.4            # NMS IoU threshold
    --img-size 640       # Input resolution
    --camera-topic /zed/zed_node/rgb/image_rect_color
```

---

## 📡 ROS2 Topics

### Published Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/gem_e4/detections` | `Detection2DArray` | Detected objects |
| `/gem_e4/annotated_image` | `Image` | Visualized detections |
| `/pacmod/steering_cmd` | `PositionWithSpeed` | Steering command |
| `/pacmod/accel_cmd` | `SystemCmdFloat` | Throttle command |

### Subscribed Topics

| Topic | Type | Description |
|-------|------|-------------|
| `/zed/zed_node/rgb/image_rect_color` | `Image` | Camera feed |
| `/navsatfix` | `NavSatFix` | GPS position |
| `/insnavgeod` | `INSNavGeod` | INS heading |
| `/pacmod/vehicle_speed_rpt` | `VehicleSpeedRpt` | Current speed |

---

## 🎮 Joystick Control

Enable/disable autonomous mode with Xbox controller:

| Button | Action |
|--------|--------|
| **LB + RB** | Enable autonomous mode |
| **LB only** | Disable autonomous mode |

---

## 🏋️ Training Custom Models

### Prepare Dataset

```bash
# Merge multiple datasets
python scripts/merge_three_datasets.py \
    --peace data/peace_dataset \
    --stop_signs data/stop_signs \
    --cones data/traffic_cones \
    --output data/combined
```

### Train Model

```bash
python scripts/train_combined_detector.py \
    --dataset data/combined/dataset.yaml \
    --model yolo11s.pt \
    --epochs 150 \
    --batch 16 \
    --device 0
```

### Run Inference

```bash
python scripts/run_inference.py \
    --model saved_models/multi_class_detector_best.pt \
    --source test_image.jpg
```

---

## 📊 Performance

| Metric | Value |
|--------|-------|
| Detection FPS | 30+ (RTX 3080) |
| Inference Time | ~15ms |
| Path Tracking Rate | 20 Hz |
| Position Accuracy | ±0.5m (RTK-GNSS) |

---

## 🛠️ Hardware Setup

### GEM E4 Sensor Suite

- **Camera**: ZED 2 Stereo Camera
- **LiDAR**: Ouster OS1-64
- **GNSS**: Septentrio AsteRx with RTK
- **Radar**: Smartmicro automotive radar
- **DBW**: PACMod 2.0 drive-by-wire

### Wiring Diagram

```
┌────────────────┐
│   Compute Box  │
│  (Jetson/PC)   │
└───────┬────────┘
        │ USB/Ethernet
    ┌───┴───┬───────┬───────┬───────┐
    │       │       │       │       │
┌───┴──┐ ┌──┴──┐ ┌──┴──┐ ┌──┴──┐ ┌──┴──┐
│ ZED2 │ │Ouster│ │ GNSS│ │Radar│ │PACMod│
└──────┘ └─────┘ └─────┘ └─────┘ └──────┘
```

---

## 🔍 Troubleshooting

### Camera not detected
```bash
# Check ZED connection
ls /dev/video*
# Restart ZED service
ros2 launch basic_launch perception/zed_camera.launch.py
```

### GNSS no fix
```bash
# Check GNSS status
ros2 topic echo /navsatfix
# Ensure clear sky view for RTK
```

### Vehicle not responding
```bash
# Check PACMod status
ros2 topic echo /pacmod/enabled
# Verify joystick connection
ls /dev/input/js*
```

---

## 👥 Contributors

- **ECE 484** - Principles of Safe Autonomy, UIUC
- [UIUC-Robotics/gem_ws](https://github.com/UIUC-Robotics/gem_ws)

---

## 📄 License

This project is developed for educational purposes at the University of Illinois Urbana-Champaign.

---

## 📚 References

- [Ultralytics YOLOv11](https://github.com/ultralytics/ultralytics)
- [ROS2 Humble Documentation](https://docs.ros.org/en/humble/)
- [PACMod Drive-by-Wire](https://github.com/astuff/pacmod2)
- [ZED ROS2 Wrapper](https://github.com/stereolabs/zed-ros2-wrapper)

