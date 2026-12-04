"""Receive YOLO JSON packets over UDP and publish /yolo_detections."""
import socket
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

HOST = "0.0.0.0"
PORT = 5006

class DetectionsUDP(Node):
    def __init__(self):
        super().__init__("detections_udp")
        self.publisher = self.create_publisher(String, "/yolo_detections", 10)
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((HOST, PORT))
        self.sock.setblocking(False)
        self.timer = self.create_timer(0.005, self.receive_packet)
        self.get_logger().info(f"YOLO UDP receiver listening on port {PORT}")

    def receive_packet(self):
        try:
            payload, _address = self.sock.recvfrom(65535)
            msg = String()
            msg.data = payload.decode("utf-8", errors="replace")
            self.publisher.publish(msg)
        except BlockingIOError:
            return
        except OSError as exc:
            self.get_logger().error(f"UDP receive error: {exc}")

    def destroy_node(self):
        self.sock.close()
        super().destroy_node()

def main(args=None):
    rclpy.init(args=args)
    node = DetectionsUDP()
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