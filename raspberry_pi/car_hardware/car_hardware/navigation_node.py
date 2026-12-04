"""
Decision-based navigation controller with guarded relay enable.
The serial bridge translates enabled decisions into short Arduino commands.
"""
import json
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class NavigationNode(Node):
    def __init__(self):
        super().__init__("navigation_node")
        self.create_subscription(String, "/ultrasonic_data", self.sensor_cb, 10)
        self.create_subscription(String, "/fusion_decision", self.fusion_cb, 10)
        self.pub = self.create_publisher(String, "/navigation_decision", 10)
        self.sensor_time = 0.0
        self.fusion_time = 0.0
        self.front = self.left = self.right = None
        self.status = None
        self.fusion = {}
        self.last_decision = None
        self.timer = self.create_timer(0.1, self.evaluate)
        self.get_logger().info("Navigation controller started")

    def sensor_cb(self, msg):
        try:
            p = msg.data.split(",")
            if len(p) >= 5 and p[0] == "D":
                self.front, self.left, self.right = map(float, p[1:4])
                self.status = p[4].strip()
                self.sensor_time = time.monotonic()
        except ValueError:
            pass

    def fusion_cb(self, msg):
        try:
            self.fusion = json.loads(msg.data)
            self.fusion_time = time.monotonic()
        except ValueError:
            self.fusion = {}

    def evaluate(self):
        now = time.monotonic()
        decision = "STOP_SENSOR_STALE"
        reason = "Ultrasonic data missing or outdated"

        if self.sensor_time and now - self.sensor_time <= 0.5:
            decision, reason = "STOP_VISION_STALE", "Fusion data missing or outdated"
            if self.fusion_time and now - self.fusion_time <= 1.0:
                fused = self.fusion.get("decision", "")
                if self.status != "SAFE" or min(self.front, self.left, self.right) <= 20:
                    decision, reason = "STOP_SENSOR_UNSAFE", "Sensor safety threshold"
                elif fused in ("STOP_SENSOR_STALE", "STOP_SENSOR_UNSAFE",
                               "STOP_CLOSE_OBSTACLE", "STOP_FRONT_OBSTACLE",
                               "STOP_VISION_CENTRE", "STOP_VISION_STALE"):
                    if fused == "STOP_FRONT_OBSTACLE":
                        if self.left > 30 and self.left >= self.right:
                            decision, reason = "PLAN_AVOID_LEFT", "Left clearance is larger"
                        elif self.right > 30:
                            decision, reason = "PLAN_AVOID_RIGHT", "Right clearance is larger"
                        else:
                            decision, reason = "STOP_NO_SAFE_ROUTE", "No measured side clearance"
                    else:
                        decision, reason = fused, "Fusion safety stop"
                elif fused == "CLEAR_FORWARD" and self.front >= 40:
                    decision, reason = "MOVE_FORWARD", "Sensors and vision currently clear"
                else:
                    decision, reason = "STOP_UNCERTAIN", "No validated movement decision"

        # Only these three explicitly approved states can energize a relay.
        motor_enable = decision in (
            "MOVE_FORWARD", "PLAN_AVOID_LEFT", "PLAN_AVOID_RIGHT"
        )
        payload = {
            "decision": decision,
            "reason": reason,
            "front_cm": self.front,
            "left_cm": self.left,
            "right_cm": self.right,
            "motor_enable": motor_enable,
            "timestamp": time.time(),
        }
        out = String()
        out.data = json.dumps(payload)
        self.pub.publish(out)
        if decision != self.last_decision:
            self.get_logger().info(
                f"Navigation state: {decision} | motor_enable={motor_enable} | {reason}"
            )
            self.last_decision = decision

def main(args=None):
    rclpy.init(args=args)
    node = NavigationNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == "__main__":
    main()