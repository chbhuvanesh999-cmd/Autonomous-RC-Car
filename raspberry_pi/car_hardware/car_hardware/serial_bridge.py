"""Arduino serial bridge: sensor publisher + guarded relay command subscriber.

Only navigation decisions explicitly marked motor_enable=true are forwarded.
Forward commands are refreshed; turn commands are one-shot on state changes.
The Arduino independently enforces an emergency stop, distance checks and a
short command watchdog.
"""
import json
import time

import serial
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 115200
FORWARD_REFRESH_SECONDS = 0.15

class SerialBridge(Node):
    def __init__(self):
        super().__init__("serial_bridge")
        self.publisher = self.create_publisher(String, "/ultrasonic_data", 10)
        self.create_subscription(
            String, "/navigation_decision", self.navigation_cb, 10
        )
        self.serial = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.05)
        self.last_motion = "STOP"
        self.last_forward_send = 0.0
        self.timer = self.create_timer(0.02, self.read_serial)
        self.get_logger().info(
            f"Serial bridge connected to {SERIAL_PORT}; relay command path ready"
        )

    def send_motor(self, direction, duration_ms):
        if not self.serial.is_open:
            return
        command = f"M,{direction},{int(duration_ms)}\n"
        try:
            self.serial.write(command.encode("ascii"))
            self.serial.flush()
        except (serial.SerialException, OSError) as exc:
            self.get_logger().error(f"Motor command write failed: {exc}")

    def navigation_cb(self, msg):
        try:
            data = json.loads(msg.data)
            decision = str(data.get("decision", "STOP"))
            enabled = data.get("motor_enable") is True
        except (ValueError, TypeError, AttributeError):
            self.send_motor("STOP", 0)
            self.last_motion = "STOP"
            return

        now = time.monotonic()
        if not enabled:
            if self.last_motion != "STOP":
                self.send_motor("STOP", 0)
            self.last_motion = "STOP"
            return

        if decision == "MOVE_FORWARD":
            if now - self.last_forward_send >= FORWARD_REFRESH_SECONDS:
                self.send_motor("FORWARD", 300)
                self.last_forward_send = now
            self.last_motion = "FORWARD"
        elif decision == "PLAN_AVOID_LEFT":
            if self.last_motion != decision:
                self.send_motor("LEFT", 220)
            self.last_motion = decision
        elif decision == "PLAN_AVOID_RIGHT":
            if self.last_motion != decision:
                self.send_motor("RIGHT", 220)
            self.last_motion = decision
        else:
            if self.last_motion != "STOP":
                self.send_motor("STOP", 0)
            self.last_motion = "STOP"

    def read_serial(self):
        try:
            if self.serial.in_waiting:
                line = self.serial.readline().decode("utf-8", errors="ignore").strip()
                if line.startswith("D,"):
                    msg = String()
                    msg.data = line
                    self.publisher.publish(msg)
        except (serial.SerialException, OSError) as exc:
            self.get_logger().error(f"Serial read error: {exc}")

    def destroy_node(self):
        try:
            if self.serial.is_open:
                self.send_motor("STOP", 0)
                self.serial.close()
        finally:
            super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = SerialBridge()
        rclpy.spin(node)
    except (serial.SerialException, OSError) as exc:
        print(f"Could not open Arduino serial port: {exc}")
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()