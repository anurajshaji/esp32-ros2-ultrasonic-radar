
import sys
import select
import termios
import tty

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32, Bool


class RadarAngleNode(Node):

    def __init__(self):
        super().__init__('radar_angle_node')

        self.angle = 90.0
        self.angle_step = 5.0
        self.scanning_active = True

        self.angle_pub = self.create_publisher(
            Float32,
            '/ultrasonic/angle_deg',
            10
        )

        self.active_pub = self.create_publisher(
            Bool,
            '/ultrasonic/angle_active',
            10
        )

        self.timer = self.create_timer(
            0.05,
            self.control_loop
        )

        self.get_logger().info("Manual Radar Angle Controller")
        self.get_logger().info("A: Left | D: Right")
        self.get_logger().info("W: Centre | S: 0 degrees")
        self.get_logger().info("SPACE: Pause/Resume")

    def control_loop(self):

        # Read keyboard input without waiting
        if select.select([sys.stdin], [], [], 0)[0]:

            key = sys.stdin.read(1).lower()

            if key == 'a':
                self.angle = max(
                    0.0,
                    self.angle - self.angle_step
                )

            elif key == 'd':
                self.angle = min(
                    180.0,
                    self.angle + self.angle_step
                )

            elif key == 'w':
                self.angle = 90.0

            elif key == 's':
                self.angle = 0.0

            elif key == ' ':
                self.scanning_active = not self.scanning_active

                status = (
                    "RESUMED" if self.scanning_active
                    else "PAUSED"
                )

                self.get_logger().info(status)

            self.get_logger().info(
                f"Radar angle: {self.angle:.1f} degrees"
            )

        # Publish current angle
        angle_msg = Float32()
        angle_msg.data = self.angle
        self.angle_pub.publish(angle_msg)

        # Publish scanning status
        active_msg = Bool()
        active_msg.data = self.scanning_active
        self.active_pub.publish(active_msg)


def main(args=None):

    rclpy.init(args=args)

    node = RadarAngleNode()

    # Save original terminal configuration
    old_settings = termios.tcgetattr(sys.stdin)

    try:
        # Enable immediate keyboard input
        tty.setraw(sys.stdin.fileno())

        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        # Restore terminal configuration
        termios.tcsetattr(
            sys.stdin,
            termios.TCSADRAIN,
            old_settings
        )

        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
