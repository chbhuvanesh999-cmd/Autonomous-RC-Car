# Autonomous RC Car using YOLOv8, ROS 2 and Ultrasonic Sensors

> **Important:** This is a reconstructed starter repository based on the project architecture and configuration previously discussed. It is not a verified copy of the exact files from the other laptop or Raspberry Pi. Review and test every file before using it on hardware.

## Architecture
Android IP Webcam → Windows laptop (YOLOv8 + OpenCV) → UDP → Raspberry Pi 4 (ROS 2 Humble) → Arduino Uno → 4-channel relay module → RC remote buttons.

## Hardware
- Raspberry Pi 4 Model B
- Arduino Uno R3
- Android phone running IP Webcam
- 3 × HC-SR04 ultrasonic sensors
- 4-channel relay module and RC car
- Normally-closed emergency-stop switch wired to Arduino D12

## Pin connections

| Arduino pin | Connection |
|---|---|
| D2 | Relay IN1 — Forward |
| D3 | Relay IN2 — Reverse |
| D4 | Relay IN3 — Right |
| D5 | Relay IN4 — Left |
| D6 / D7 | Front HC-SR04 TRIG / ECHO |
| D8 / D9 | Left HC-SR04 TRIG / ECHO |
| D10 / D11 | Right HC-SR04 TRIG / ECHO |
| D12 | Normally-closed emergency-stop circuit to GND |

For each RC remote button, connect the corresponding relay channel's COM and
NO contacts across the two button switch contacts. Leave NC unused. The
Arduino firmware defaults to active-LOW relay inputs; verify the actual
module's polarity and change `RELAY_ACTIVE_LOW` if needed.

## Software
- Python 3.10/3.11, Ultralytics YOLOv8, OpenCV, NumPy
- Ubuntu 22.04 + ROS 2 Humble on Raspberry Pi
- Arduino IDE

## Setup: Windows
```powershell
py -3.11 -m venv yolo_env
.\yolo_env\Scripts\python.exe -m pip install --upgrade pip
.\yolo_env\Scripts\python.exe -m pip install -r requirements.txt
```
Edit `windows_yolo/yolo_phone.py` and set the current IP Webcam URL in
`STREAM_URL` and the Raspberry Pi address in `PI_IP`. Then run:
```powershell
.\yolo_env\Scripts\python.exe windows_yolo\yolo_phone.py
```
The first run downloads `yolov8n.pt` automatically.

## Setup: Raspberry Pi (ROS 2 Humble)
Copy `raspberry_pi/car_hardware` into `~/autonomous_car_ws/src/car_hardware`.
Then:
```bash
source /opt/ros/humble/setup.bash
cd ~/autonomous_car_ws
rosdep install --from-paths src --ignore-src -r -y
sudo apt install -y python3-serial
colcon build --packages-select car_hardware
source install/setup.bash
```
Start each node in its own terminal (source ROS and workspace setup in each):
```bash
ros2 run car_hardware serial_bridge
ros2 run car_hardware detections_udp
ros2 run car_hardware fusion_node
ros2 run car_hardware navigation_node
```

## Relay control protocol
The navigation node publishes JSON on `/navigation_decision`. The serial
bridge forwards only explicitly enabled decisions to the Arduino:
- `MOVE_FORWARD` → short forward pulses, refreshed while the path remains clear
- `PLAN_AVOID_LEFT` → one short left pulse
- `PLAN_AVOID_RIGHT` → one short right pulse
- Any stop, stale data, invalid decision or disabled command → STOP

Arduino independently limits pulse durations, checks front/side clearance,
monitors the emergency-stop circuit and turns all relays off if commands stop
arriving. Reverse is available only as a short serial command; autonomous
navigation does not currently select reverse.

## Safety and limitations
- **Do not run the car on the floor during first tests. Keep wheels raised.**
- Fit and test the normally-closed D12 emergency-stop switch before connecting
  the relay outputs to the RC remote.
- Verify relay polarity, COM/NO terminals, remote switch pads and direction
  mapping with the actual hardware. The pin map is a software/wiring convention,
  not a guarantee about the relay module.
- The Arduino relay control and ROS command path are implemented, but the
  complete physical system has not been tested in this environment.
- A single forward-facing phone camera does not provide reliable metric
  distance or exact localization. Exact 5 m travel and exact path rejoining
  cannot be guaranteed without encoders or another localization source.
- HC-SR04 sensors can miss angled, soft, narrow or low obstacles.
- Provide a separate, accessible means to remove motor power immediately.

## Project status
This is a reconstructed starter implementation. Replace reconstructed files
with original tested source where available, and commission the hardware
step-by-step before autonomous operation.
