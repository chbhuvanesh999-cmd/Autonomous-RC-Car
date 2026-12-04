"""Conservative ultrasonic + YOLO freshness fusion. Publishes JSON decisions."""
import json
import time
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class FusionNode(Node):
    def __init__(self):
        super().__init__("fusion_node")
        self.create_subscription(String, "/ultrasonic_data", self.sensor_cb, 10)
        self.create_subscription(String, "/yolo_detections", self.vision_cb, 10)
        self.pub = self.create_publisher(String, "/fusion_decision", 10)
        self.front = self.left = self.right = None
        self.sensor_status = None
        self.sensor_time = 0.0
        self.vision_time = 0.0
        self.objects = []
        self.timer = self.create_timer(0.1, self.evaluate)

    def sensor_cb(self, msg):
        try:
            parts = msg.data.split(",")
            if len(parts) < 5 or parts[0] != "D":
                return
            self.front, self.left, self.right = map(float, parts[1:4])
            self.sensor_status = parts[4].strip()
            self.sensor_time = time.monotonic()
        except ValueError:
            self.get_logger().warning(f"Invalid ultrasonic line: {msg.data}")

    def vision_cb(self, msg):
        try:
            data = json.loads(msg.data)
            self.objects = [
                obj for obj in data.get("detections", [])
                if float(obj.get("conf", obj.get("confidence", 0.0))) >= 0.60
            ]
            self.vision_time = time.monotonic()
        except (ValueError, TypeError, AttributeError):
            self.get_logger().warning("Invalid YOLO JSON packet")

    def evaluate(self):
        now = time.monotonic()
        decision = "CLEAR_FORWARD"
        if not self.sensor_time or now - self.sensor_time > 0.5:
            decision = "STOP_SENSOR_STALE"
        elif self.sensor_status != "SAFE" or min(self.front, self.left, self.right) <= 20:
            decision = "STOP_CLOSE_OBSTACLE"
        elif not self.vision_time or now - self.vision_time > 1.0:
            decision = "STOP_VISION_STALE"
        elif self.front < 40:
            decision = "STOP_FRONT_OBSTACLE"
        else:
            width = 1920.0
            # Camera detections are treated conservatively; bounding-box centre
            # is not a metric distance or a validated collision prediction.
            for obj in self.objects:
                bbox = obj.get("bbox")
                cx = obj.get("center_x")
                if cx is None and isinstance(bbox, list) and len(bbox) == 4:
                    cx = (float(bbox[0]) + float(bbox[2])) / 2.0
                if cx is not None and width * 0.35 <= float(cx) <= width * 0.65:
                    decision = "STOP_VISION_CENTRE"
                    break

        out = String()
        out.data = json.dumps({
            "decision": decision,
            "front_cm": self.front,
            "left_cm": self.left,
            "right_cm": self.right,
            "objects": self.objects,
            "timestamp": time.time(),
        })
        self.pub.publish(out)

def main(args=None):
    rclpy.init(args=args)
    node = FusionNode()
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