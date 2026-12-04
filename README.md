# Autonomous RC Car using YOLOv8, ROS 2 and Ultrasonic Sensors

> **Important:** This is a reconstructed starter repository based on the project architecture and configuration previously discussed. It is not a verified copy of the exact files from the other laptop or Raspberry Pi. Review and test every file before using it on hardware.

## Architecture

Android IP Webcam → Windows laptop (YOLOv8 + OpenCV) → UDP → Raspberry Pi 4 (ROS 2 Humble) → Arduino Uno (ultrasonic sensing) → relay interface / RC remote.

## Hardware
- Raspberry Pi 4 Model B
- Arduino Uno R3
- Android phone running IP Webcam
- 3 × HC-SR04 ultrasonic sensors
- 4-channel relay module
- RC car and remote controller
- Windows laptop with NVIDIA GPU (optional; CPU can also run YOLO more slowly)

## Software
- Python 3.10/3.11
- Ultralytics YOLOv8
- OpenCV, NumPy
- Ubuntu 22.04 + ROS 2 Humble on Raspberry Pi
- Arduino IDE

## Repository layout
- `windows_yolo/`: phone-camera YOLO detector and UDP sender
- `raspberry_pi/car_hardware/`: ROS 2 package
- `arduino/`: Arduino sensor firmware
- `docs/`: architecture and wiring notes

## Setup: Windows
```powershell
py -3.11 -m venv yolo_env
.\yolo_env\Scripts\python.exe -m pip install --upgrade pip
.\yolo_env\Scripts\python.exe -m pip install -r requirements.txt
```
Edit `windows_yolo/yolo_phone.py` and set:
- `STREAM_URL` to the current IP Webcam `/video` URL shown by the phone
- `PI_IP` to the Raspberry Pi's current IP address
- `PI_PORT` to `5006` unless you also change the receiver

Run:
```powershell
.\yolo_env\Scripts\python.exe windows_yolo\yolo_phone.py
```
The first run downloads the YOLO model weights (`yolov8n.pt`) automatically.

## Setup: Raspberry Pi (ROS 2 Humble)
Copy `raspberry_pi/car_hardware` into:
`~/autonomous_car_ws/src/car_hardware`

Then:
```bash
source /opt/ros/humble/setup.bash
cd ~/autonomous_car_ws
rosdep install --from-paths src --ignore-src -r -y
sudo apt install -y python3-serial
colcon build --packages-select car_hardware
source install/setup.bash
```

Start each node in its own terminal (source ROS and workspace setup in every terminal):
```bash
ros2 run car_hardware serial_bridge
ros2 run car_hardware detections_udp
ros2 run car_hardware fusion_node
ros2 run car_hardware navigation_node
```

Topics:
- `/ultrasonic_data` (`std_msgs/String`): Arduino serial line, e.g. `D,87,24,30,SAFE`
- `/yolo_detections` (`std_msgs/String`): JSON from Windows YOLO sender
- `/fusion_decision` (`std_msgs/String`): fused safety decision JSON
- `/navigation_decision` (`std_msgs/String`): navigation decision JSON

## Arduino
Open `arduino/rc_car_controller/rc_car_controller.ino` in Arduino IDE and upload only after checking pin wiring and sensor voltage compatibility. This starter sketch **does not energize relays or drive the car**.

## Safety and limitations
- The navigation node publishes decisions only; it does not command motors.
- The Arduino sketch deliberately keeps relay outputs inactive. Relay actuation is not implemented.
- HC-SR04 sensors can miss angled, soft, narrow or low obstacles.
- A single forward-facing phone camera does not provide reliable metric distance or exact position. Without wheel encoders or another localization source, exact 5 m travel and exact path rejoining cannot be guaranteed.
- Never connect relay contacts to arbitrary PCB points. Verify the remote button switch pads electrically with power disconnected.
- Test with wheels lifted and an accessible physical emergency stop before any motor testing.

## Project status
This repository is a starter reconstruction for organizing and continuing development. Replace any reconstructed file with your original tested source if available.