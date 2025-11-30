# GEM E4 Linux Deployment Guide

Since the GEM E4 runs on a **Linux system**, this guide provides specific instructions for deploying YOLO on the vehicle's embedded computer.

## 🐧 Linux System Requirements

### Typical GEM E4 Setup
- **OS**: Ubuntu 18.04/20.04/22.04 or similar
- **Platform**: x86_64 or ARM64 (NVIDIA Jetson)
- **RAM**: 4GB minimum, 8GB+ recommended
- **Python**: 3.8+

### Check Your System
```bash
# Check OS version
cat /etc/os-release

# Check Python version
python3 --version

# Check architecture
uname -m

# Check GPU (if NVIDIA)
nvidia-smi
```

## 📦 Installation on GEM E4 Linux System

### 1. Transfer Files to GEM E4

```bash
# From your development machine, copy the entire deployment package
scp -r gem_e4_deployment/ user@gem-e4-ip:/home/user/

# Or use rsync for better performance
rsync -avz --progress gem_e4_deployment/ user@gem-e4-ip:/home/user/gem_e4_deployment/

# Copy the model files
scp -r saved_models/ user@gem-e4-ip:/home/user/saved_models/
```

### 2. Install Dependencies on GEM E4

SSH into the GEM E4 and install required packages:

```bash
# SSH into GEM E4
ssh user@gem-e4-ip

# Update package list
sudo apt update

# Install system dependencies
sudo apt install -y python3-pip python3-dev python3-venv
sudo apt install -y libopencv-dev python3-opencv
sudo apt install -y v4l-utils  # For camera utilities

# Create virtual environment (recommended)
cd ~/gem_e4_deployment
python3 -m venv venv
source venv/bin/activate

# Install Python packages
pip install --upgrade pip
pip install opencv-python numpy ultralytics torch torchvision
```

### 3. For NVIDIA Jetson (if applicable)

```bash
# Jetson-specific PyTorch installation
# Check your JetPack version first
dpkg -l | grep nvidia

# Install PyTorch for Jetson (example for JetPack 5.x)
# Visit: https://forums.developer.nvidia.com/t/pytorch-for-jetson/72048

# Install ultralytics with CUDA support
pip install ultralytics
```

## 🎥 Camera Setup on Linux

### USB Camera

```bash
# List available cameras
ls -l /dev/video*

# Check camera details
v4l2-ctl --list-devices

# Test camera (shows info)
v4l2-ctl -d /dev/video0 --all

# Quick camera test with OpenCV
python3 -c "import cv2; cap = cv2.VideoCapture(0); print('Camera OK' if cap.isOpened() else 'Camera FAILED'); cap.release()"
```

### Camera Permissions

```bash
# Add user to video group for camera access
sudo usermod -a -G video $USER

# Apply changes (logout/login or use)
newgrp video

# Check permissions
groups $USER
```

### IP Camera (RTSP)

```bash
# Test RTSP stream
ffplay rtsp://192.168.1.100:554/stream

# Or with OpenCV
python3 -c "import cv2; cap = cv2.VideoCapture('rtsp://192.168.1.100:554/stream'); print('Stream OK' if cap.isOpened() else 'Stream FAILED'); cap.release()"
```

## 🚀 Running on GEM E4 Linux

### First Time Setup

```bash
cd ~/gem_e4_deployment

# Make scripts executable
chmod +x scripts/run_gem_e4_detector.sh
chmod +x scripts/*.sh

# Run setup test
python3 test_gem_e4_setup.py
```

### Run Detector

```bash
# Activate virtual environment (if using)
source ~/gem_e4_deployment/venv/bin/activate

# Run with launcher script
cd ~/gem_e4_deployment/scripts
./run_gem_e4_detector.sh

# Or run directly
cd ~/gem_e4_deployment
python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt
```

### Headless Operation (No Display)

For deployment without GUI/monitor:

```bash
# Run in headless mode
python3 gem_e4_yolo_detector.py \
    --model ../saved_models/multi_class_detector_best.pt \
    --no-display \
    --save-video

# Or use the launcher (edit to add --no-display)
./scripts/run_gem_e4_detector.sh
```

## 🔄 Auto-Start on Boot (Systemd Service)

### Create Systemd Service

```bash
# Create service file
sudo nano /etc/systemd/system/gem-e4-detector.service
```

Add the following content:

```ini
[Unit]
Description=GEM E4 YOLO Object Detector
After=network.target
StartLimitIntervalSec=0

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/gem_e4_deployment
Environment="PATH=/home/YOUR_USERNAME/gem_e4_deployment/venv/bin"
ExecStart=/home/YOUR_USERNAME/gem_e4_deployment/venv/bin/python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt --no-display --save-video
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

### Enable and Manage Service

```bash
# Reload systemd
sudo systemctl daemon-reload

# Enable service (start on boot)
sudo systemctl enable gem-e4-detector.service

# Start service now
sudo systemctl start gem-e4-detector.service

# Check status
sudo systemctl status gem-e4-detector.service

# View logs
sudo journalctl -u gem-e4-detector.service -f

# Stop service
sudo systemctl stop gem-e4-detector.service

# Disable auto-start
sudo systemctl disable gem-e4-detector.service
```

## 📊 Performance Optimization for Linux

### CPU Governor (for better performance)

```bash
# Check current governor
cat /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor

# Set to performance mode
echo performance | sudo tee /sys/devices/system/cpu/cpu*/cpufreq/scaling_governor

# Make permanent (add to /etc/rc.local)
```

### GPU Settings (NVIDIA Jetson)

```bash
# Maximum performance mode
sudo nvpmodel -m 0
sudo jetson_clocks

# Check GPU usage while running
tegrastats
```

### Reduce Image Size for Better FPS

```bash
python3 gem_e4_yolo_detector.py \
    --model ../saved_models/multi_class_detector_best.pt \
    --img-size 416 \
    --conf 0.6 \
    --no-display
```

## 🔍 Monitoring and Debugging

### Check System Resources

```bash
# CPU and memory usage
htop

# GPU usage (NVIDIA)
watch -n 1 nvidia-smi

# Disk space
df -h

# Check running process
ps aux | grep python
```

### View Logs in Real-Time

```bash
# Event log
tail -f ../gem_e4_logs/session_*/events.txt

# Performance metrics
tail -f ../gem_e4_logs/session_*/performance.jsonl | python3 -m json.tool

# Detection log
tail -f ../gem_e4_logs/session_*/detections.jsonl | python3 -m json.tool
```

### Remote Monitoring via SSH

```bash
# SSH with X11 forwarding (to see display remotely)
ssh -X user@gem-e4-ip

# Then run normally
cd ~/gem_e4_deployment
python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt
```

## 🌐 Network Configuration

### Static IP for Camera

Edit network configuration to set static IP:

```bash
# For Ubuntu 18.04+ (netplan)
sudo nano /etc/netplan/01-netcfg.yaml
```

Example configuration:

```yaml
network:
  version: 2
  renderer: networkd
  ethernets:
    eth0:
      addresses:
        - 192.168.1.10/24
      gateway4: 192.168.1.1
      nameservers:
        addresses: [8.8.8.8, 8.8.4.4]
```

Apply changes:

```bash
sudo netplan apply
```

## 🔐 Security Considerations

### File Permissions

```bash
# Set proper permissions
chmod 755 ~/gem_e4_deployment
chmod 644 ~/gem_e4_deployment/*.py
chmod 755 ~/gem_e4_deployment/scripts/*.sh
chmod 600 ~/gem_e4_deployment/gem_e4_config.json
```

### Firewall (if needed)

```bash
# Allow SSH
sudo ufw allow ssh

# Allow RTSP (if using IP cameras)
sudo ufw allow 554/tcp

# Enable firewall
sudo ufw enable
```

## 📝 Log Management

### Automatic Log Rotation

Create log rotation config:

```bash
sudo nano /etc/logrotate.d/gem-e4-detector
```

Add:

```
/home/YOUR_USERNAME/gem_e4_logs/session_*/events.txt {
    weekly
    rotate 4
    compress
    missingok
    notifempty
    create 0644 YOUR_USERNAME YOUR_USERNAME
}
```

### Clean Old Logs

```bash
# Create cleanup script
nano ~/gem_e4_deployment/scripts/cleanup_logs.sh
```

Add:

```bash
#!/bin/bash
# Delete logs older than 7 days
find ~/gem_e4_logs/ -type f -mtime +7 -delete
echo "Old logs cleaned up"
```

Make executable and add to cron:

```bash
chmod +x ~/gem_e4_deployment/scripts/cleanup_logs.sh

# Add to crontab (runs daily at 2 AM)
crontab -e
# Add line:
0 2 * * * /home/YOUR_USERNAME/gem_e4_deployment/scripts/cleanup_logs.sh
```

## 🔧 Troubleshooting Linux-Specific Issues

### Camera Not Accessible

```bash
# Check if camera is detected
lsusb
dmesg | grep -i video

# Check permissions
ls -l /dev/video0

# Add user to video group
sudo usermod -a -G video $USER
```

### GPU Not Detected

```bash
# Check NVIDIA driver
nvidia-smi

# Check CUDA
nvcc --version

# Verify PyTorch sees GPU
python3 -c "import torch; print(f'CUDA: {torch.cuda.is_available()}')"
```

### Memory Issues

```bash
# Check memory
free -h

# Create swap file if needed
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Low FPS on ARM/Jetson

```bash
# Use maximum performance mode
sudo nvpmodel -m 0
sudo jetson_clocks

# Use smaller model
python3 gem_e4_yolo_detector.py --model yolo11n.pt --img-size 320

# Enable TensorRT optimization (advanced)
# See: https://docs.ultralytics.com/integrations/tensorrt/
```

## 📦 Backup and Updates

### Backup Configuration

```bash
# Backup deployment directory
tar -czf gem_e4_deployment_backup_$(date +%Y%m%d).tar.gz ~/gem_e4_deployment

# Copy to safe location
scp gem_e4_deployment_backup_*.tar.gz user@backup-server:/backups/
```

### Update Model

```bash
# Copy new model to GEM E4
scp new_model.pt user@gem-e4-ip:/home/user/saved_models/

# Update config or command line to use new model
```

## 🚗 Integration with GEM E4 Systems

### ROS Integration (if applicable)

```bash
# Install ROS dependencies
sudo apt install ros-noetic-cv-bridge  # or your ROS version

# Modify gem_e4_yolo_detector.py to publish to ROS topics
# See ROS integration section in main deployment guide
```

### CAN Bus Interface

```bash
# Install CAN utilities
sudo apt install can-utils

# Bring up CAN interface
sudo ip link set can0 type can bitrate 500000
sudo ip link set up can0

# Monitor CAN bus
candump can0
```

## 📈 Performance Benchmarks (Linux)

### Expected Performance

| Platform | Model | Input Size | FPS |
|----------|-------|------------|-----|
| x86 CPU (i5) | YOLOv8n | 640 | 15-20 |
| x86 CPU (i5) | YOLOv8s | 640 | 10-15 |
| Jetson Xavier | YOLOv8n | 640 | 50-70 |
| Jetson Xavier | YOLOv8s | 640 | 35-50 |
| Jetson Orin | YOLOv8n | 640 | 100+ |
| Jetson Orin | YOLOv8s | 640 | 70-90 |

### Benchmark Your System

```bash
# Run with performance logging
python3 gem_e4_yolo_detector.py \
    --model ../saved_models/multi_class_detector_best.pt \
    --no-display \
    > performance.log 2>&1

# Check average FPS from logs
grep "FPS" performance.log
```

## 🎯 Recommended Configuration for GEM E4

```bash
# For real-time operation on typical Linux embedded system
python3 gem_e4_yolo_detector.py \
    --model ../saved_models/multi_class_detector_best.pt \
    --camera 0 \
    --conf 0.6 \
    --iou 0.4 \
    --img-size 640 \
    --no-display \
    --save-video
```

## ✅ Pre-Deployment Checklist

- [ ] Files transferred to GEM E4
- [ ] Dependencies installed
- [ ] Virtual environment created
- [ ] Camera tested and working
- [ ] Model files in place
- [ ] Setup test passed
- [ ] Performance acceptable
- [ ] Logs directory writable
- [ ] Network configured (if using IP camera)
- [ ] Permissions correct
- [ ] Systemd service configured (optional)
- [ ] Backup created

## 📞 Support Commands

```bash
# Full system test
cd ~/gem_e4_deployment
python3 test_gem_e4_setup.py

# Quick detector test (10 seconds)
timeout 10 python3 gem_e4_yolo_detector.py --model ../saved_models/multi_class_detector_best.pt --no-display

# Check service status
sudo systemctl status gem-e4-detector.service

# View recent logs
tail -n 100 ../gem_e4_logs/session_*/events.txt
```

---

**Platform**: Linux (Ubuntu/Debian/Jetson)  
**Target**: GEM E4 Autonomous Vehicle  
**Version**: 1.0  
**Last Updated**: November 11, 2025

