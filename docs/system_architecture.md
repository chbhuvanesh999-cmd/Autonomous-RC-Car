# System architecture

```text
Android phone (IP Webcam)
        |
        | HTTP video stream
        v
Windows laptop (YOLOv8 + OpenCV)
        |
        | UDP JSON, port 5006
        v
Raspberry Pi 4 (ROS 2 Humble)
  |                     |
  | USB serial          | /yolo_detections
  v                     v
Arduino Uno         detections_udp
  |                     |
  | /ultrasonic_data    |
  +----------> fusion_node
                    |
                    v
             navigation_node
                    |
                    v
           /navigation_decision
```

The navigation node is decision-only. No motor command or relay actuation is implemented in this starter repository.