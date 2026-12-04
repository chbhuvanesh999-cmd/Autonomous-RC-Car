# Autonomous RC Car using YOLOv8, ROS 2 and Ultrasonic Sensors

> **Starter repository notice:** This is a reconstructed starter based on the project architecture and configuration discussed previously. It is not a verified copy of the exact source files from the other laptop or Raspberry Pi. Review and test all files before hardware use.

## Architecture
Android IP Webcam → Windows laptop (YOLOv8 + OpenCV) → UDP → Raspberry Pi 4 (ROS 2 Humble) → Arduino Uno (ultrasonic sensing).

## Hardware
- Raspberry Pi 4 Model B
- Arduino Uno R3
- Android phone running IP Webcam
- 3 × HC-SR04 ultrasonic sensors
- 4-channel relay module and RC car

## Software
- Python 3.10/3.11, Ultralytics YOLOv8, OpenCV, NumPy
- Ubuntu 22.04 + ROS 2 Humble on Raspberry Pi
- Arduino IDE

## Safety and limitations
- The navigation node is decision-only and does not actuate relays or motors.
- The Arduino starter sketch does not energize relays or drive the car.
- A single forward-facing phone camera cannot provide reliable metric distance or exact localization. Exact 5 m travel and exact path rejoining cannot be guaranteed without encoders or another localization source.
- Verify relay contact mapping, logic, power isolation and emergency stop before any motor test. Keep wheels lifted during initial tests.

## Project status
This repository is a starter reconstruction for organizing and continuing development. Replace reconstructed files with original tested source where available.