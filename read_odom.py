"""
Reads the robot's odometry and prints where it is, which way it faces,
and how fast it is moving.

Needs (with the bridge task that includes /model/robot/odometry):
  1. pixi run gz sim -r my_world.sdf
  2. pixi run bridge
  3. pixi run python read_odom.py

Run drive_ros.py at the same time and watch x, y and heading change.
"""
import math

import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry


def yaw_from_quaternion(q):
    """Heading in radians (0 = facing +x, positive = turned left)."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class OdomReader(Node):
    def __init__(self):
        super().__init__("odom_reader")
        self.create_subscription(Odometry, "/model/robot/odometry", self.on_odom, 10)
        self.count = 0
        self.printed_info = False

    def on_odom(self, msg):
        if not self.printed_info:
            self.get_logger().info(
                f"frame={msg.header.frame_id}  child_frame={msg.child_frame_id}"
            )
            self.printed_info = True

        # Odometry arrives fast (often 50+ per second); print about 2 per second
        self.count += 1
        if self.count % 25:
            return

        p = msg.pose.pose.position          # where the robot is (metres)
        q = msg.pose.pose.orientation       # which way it faces (quaternion)
        v = msg.twist.twist                 # how fast it moves (in the robot's own frame)

        heading = math.degrees(yaw_from_quaternion(q))
        self.get_logger().info(
            f"x {p.x:6.2f}m  y {p.y:6.2f}m  heading {heading:+7.1f} deg  |  "
            f"forward {v.linear.x:5.2f} m/s  turning {math.degrees(v.angular.z):+6.1f} deg/s"
        )


def main():
    rclpy.init()
    node = OdomReader()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()