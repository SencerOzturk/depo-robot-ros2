# 🤖 Autonomous Inventory Robot Simulation

Simulation-based autonomous inventory counting and tracking robot for logistics warehouses.

## 🛠️ Technologies
| Component | Technology |
|-----------|-----------|
| Robot Middleware | ROS 2 Humble |
| Simulation | Gazebo 11 |
| Mapping | SLAM Toolbox |
| Navigation | Nav2 |
| Object Detection | YOLOv8 |
| Image Processing | OpenCV |
| Dashboard | Flask |

## 📋 Features
- ✅ Real-time warehouse mapping with SLAM
- ✅ Autonomous navigation with Nav2
- ✅ Custom trained YOLOv8 model (shelf, box, empty shelf detection)
- ✅ Live web dashboard with camera feed and robot position
- ✅ 3D warehouse environment with shelves and boxes

## 🚀 Installation

### Requirements
- Ubuntu 22.04
- ROS 2 Humble
- Gazebo 11

### Setup
```bash
# Clone repo
git clone https://github.com/KULLANICI_ADIN/depo-robot-ros2.git
cd depo-robot-ros2

# Install dependencies
sudo apt install ros-humble-navigation2 ros-humble-slam-toolbox
pip3 install ultralytics flask flask-socketio

# Build
cd ~/depo_robot_ws
colcon build
source install/setup.bash
```

## ▶️ Run

### Terminal 1 — Gazebo
```bash
export TURTLEBOT3_MODEL=waffle
ros2 launch depo_robot depo_world.launch.py
```

### Terminal 2 — YOLOv8
```bash
ros2 run depo_robot yolo_node
```

### Terminal 3 — Dashboard
```bash
ros2 run depo_robot dashboard_node
```

Open browser: http://localhost:5000

## 📊 YOLOv8 Model Results
| Class | mAP50 |
|-------|-------|
| kutu (box) | 99.1% |
| bos_raf (empty shelf) | 93.6% |
| depo-robot | 16.1% |

## 👤 Author
Muhammed Sencer Öztürk
