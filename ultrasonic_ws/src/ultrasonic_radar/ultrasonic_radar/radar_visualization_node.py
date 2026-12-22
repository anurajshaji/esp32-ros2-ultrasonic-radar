import math

import rclpy
from rclpy.node import Node

from std_msgs.msg import Float32, Bool
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point


class RadarVisualizationNode(Node):

    def __init__(self):
        super().__init__('radar_visualization_node')

        self.distance_cm = None
        self.angle_deg = 90.0
        self.active = True
        self.last_distance_time = None

        self.max_range = 4.0  # metres

        self.create_subscription(
            Float32,
            '/ultrasonic/distance',
            self.distance_callback,
            10
        )

        self.create_subscription(
            Float32,
            '/ultrasonic/angle_deg',
            self.angle_callback,
            10
        )

        self.create_subscription(
            Bool,
            '/ultrasonic/angle_active',
            self.active_callback,
            10
        )

        self.marker_pub = self.create_publisher(
            MarkerArray,
            '/ultrasonic/radar_markers',
            10
        )

        self.create_timer(0.1, self.publish_radar)

        self.get_logger().info('Radar visualization node started.')

    def distance_callback(self, msg):
        self.distance_cm = float(msg.data)
        self.last_distance_time = self.get_clock().now()

    def angle_callback(self, msg):
        self.angle_deg = max(0.0, min(180.0, float(msg.data)))

    def active_callback(self, msg):
        self.active = msg.data

    def make_marker(self, marker_id, marker_type, namespace):
        marker = Marker()
        marker.header.frame_id = 'map'
        marker.header.stamp = self.get_clock().now().to_msg()
        marker.ns = namespace
        marker.id = marker_id
        marker.type = marker_type
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0
        return marker

    def add_arc(self, array, radius, marker_id):
        marker = self.make_marker(
            marker_id, Marker.LINE_STRIP, 'radar_rings'
        )
        marker.scale.x = 0.015
        marker.color.r = 0.1
        marker.color.g = 0.65
        marker.color.b = 0.2
        marker.color.a = 0.8

        for i in range(101):
            angle = math.pi * i / 100.0
            point = Point()
            point.x = radius * math.cos(angle)
            point.y = radius * math.sin(angle)
            point.z = 0.0
            marker.points.append(point)

        array.markers.append(marker)

    def add_line(self, array, x1, y1, x2, y2, marker_id,
                 namespace, r, g, b, width):
        marker = self.make_marker(
            marker_id, Marker.LINE_STRIP, namespace
        )
        marker.scale.x = width
        marker.color.r = r
        marker.color.g = g
        marker.color.b = b
        marker.color.a = 1.0

        p1 = Point()
        p1.x, p1.y = x1, y1

        p2 = Point()
        p2.x, p2.y = x2, y2

        marker.points = [p1, p2]
        array.markers.append(marker)

    def publish_radar(self):
        array = MarkerArray()

        # Draw semicircular range rings.
        for i, radius in enumerate(
            [0.5, 1.0, 1.5, 2.0, 3.0, 4.0]
        ):
            self.add_arc(array, radius, i)

        # Draw the horizontal baseline.
        self.add_line(
            array, -self.max_range, 0.0,
            self.max_range, 0.0, 10,
            'radar_baseline', 0.2, 0.8, 0.2, 0.02
        )

        # Draw the manually selected direction.
        theta = math.radians(self.angle_deg)
        end_x = self.max_range * math.cos(theta)
        end_y = self.max_range * math.sin(theta)

        self.add_line(
            array, 0.0, 0.0, end_x, end_y, 11,
            'radar_direction', 0.0, 0.8, 1.0, 0.025
        )

        # Check whether the latest distance is fresh.
        fresh = False
        if self.last_distance_time is not None:
            elapsed = (
                self.get_clock().now() -
                self.last_distance_time
            ).nanoseconds / 1e9
            fresh = elapsed < 0.5

        valid = (
            fresh and self.active and
            self.distance_cm is not None and
            0.0 < self.distance_cm <= self.max_range * 100
        )

        if valid:
            distance_m = self.distance_cm / 100.0

            x = distance_m * math.cos(theta)
            y = distance_m * math.sin(theta)

            if self.distance_cm < 5:
                color = (1.0, 0.0, 0.0)
            elif self.distance_cm <= 10:
                color = (1.0, 0.5, 0.0)
            else:
                color = (0.0, 1.0, 0.0)

            # Target marker.
            target = self.make_marker(
                20, Marker.SPHERE, 'radar_target'
            )
            target.pose.position.x = x
            target.pose.position.y = y
            target.pose.position.z = 0.05
            target.scale.x = 0.12
            target.scale.y = 0.12
            target.scale.z = 0.12
            target.color.r = color[0]
            target.color.g = color[1]
            target.color.b = color[2]
            target.color.a = 1.0
            array.markers.append(target)

            # Distance label.
            label = self.make_marker(
                21, Marker.TEXT_VIEW_FACING, 'radar_label'
            )
            label.pose.position.x = x
            label.pose.position.y = y + 0.15
            label.pose.position.z = 0.1
            label.scale.z = 0.13
            label.color.r = 1.0
            label.color.g = 1.0
            label.color.b = 1.0
            label.color.a = 1.0
            label.text = f'{self.distance_cm:.1f} cm'
            array.markers.append(label)

        else:
            # Remove old target and label when no valid echo arrives.
            for marker_id, namespace in [
                (20, 'radar_target'),
                (21, 'radar_label')
            ]:
                marker = self.make_marker(
                    marker_id, Marker.SPHERE, namespace
                )
                marker.action = Marker.DELETE
                array.markers.append(marker)

        self.marker_pub.publish(array)


def main(args=None):
    rclpy.init(args=args)
    node = RadarVisualizationNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
