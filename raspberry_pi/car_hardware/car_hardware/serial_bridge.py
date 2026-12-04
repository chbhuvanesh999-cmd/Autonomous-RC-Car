"""Read Arduino sensor lines and publish them on /ultrasonic_data."""
import serial
import rclpy
from rclpy.node import Node
from std_msgs.msg import String

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 115200

class SerialBridge(Node):
    def __init__(self):
        super().__init__("serial_bridge")
        self.publisher = self.create_publisher(String, "/ultrasonic_data", 10)
        self.serial = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.2)
        self.timer = self.create_timer(0.02, self.read_serial)
        self.get_logger().info(f"Serial bridge connected to {SERIAL_PORT}")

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