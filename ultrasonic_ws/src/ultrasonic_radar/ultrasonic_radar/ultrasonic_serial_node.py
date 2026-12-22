
import re
import time
import serial

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32
from sensor_msgs.msg import Range


class UltrasonicSerialNode(Node):

    def __init__(self):
        super().__init__('ultrasonic_serial_node')

        # Serial configuration
        self.serial_port = '/dev/ttyUSB0'
        self.baud_rate = 115200

        # ROS 2 publishers
        self.distance_pub = self.create_publisher(
            Float32,
            '/ultrasonic/distance',
            10
        )

        self.range_pub = self.create_publisher(
            Range,
            '/ultrasonic/range',
            10
        )

        # Connect ESP32
        try:
            self.ser = serial.Serial(
                self.serial_port,
                self.baud_rate,
                timeout=0.05
            )

            time.sleep(2)
            self.get_logger().info('ESP32 connected successfully')

        except serial.SerialException as error:
            self.get_logger().error(
                f'Unable to connect to ESP32: {error}'
            )
            raise

        # Read serial data periodically
        self.timer = self.create_timer(
            0.05,
            self.read_sensor
        )

    def read_sensor(self):

        try:
            line = self.ser.readline().decode(
                'utf-8',
                errors='ignore'
            ).strip()

            if not line:
                return

            # Extract distance from ESP32 output
            match = re.search(
                r'Distance:\s*([0-9]+(?:\.[0-9]+)?)\s*cm',
                line
            )

            if not match:
                return

            distance_cm = float(match.group(1))

            # Reject invalid measurements
            if not 2.0 <= distance_cm <= 400.0:
                return

            # Publish distance in centimetres
            distance_msg = Float32()
            distance_msg.data = distance_cm

            self.distance_pub.publish(distance_msg)

            # Publish standard ROS Range message in metres
            range_msg = Range()
            range_msg.header.stamp = self.get_clock().now().to_msg()
            range_msg.header.frame_id = 'ultrasonic_sensor'
            range_msg.radiation_type = Range.ULTRASOUND
            range_msg.field_of_view = 0.26
            range_msg.min_range = 0.02
            range_msg.max_range = 4.0
            range_msg.range = distance_cm / 100.0

            self.range_pub.publish(range_msg)

            self.get_logger().info(
                f'Distance: {distance_cm:.2f} cm'
            )

        except serial.SerialException as error:
            self.get_logger().error(
                f'Serial communication error: {error}'
            )

    def destroy_node(self):
        if hasattr(self, 'ser') and self.ser.is_open:
            self.ser.close()

        super().destroy_node()


def main(args=None):

    rclpy.init(args=args)

    node = UltrasonicSerialNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
