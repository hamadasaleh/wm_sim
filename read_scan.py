"""
Reads the lidar and prints how far the nearest thing is
in front, to the left, behind and to the right of the robot.

Needs 3 terminals:
  1. pixi run gz sim -r my_world.sdf
  2. pixi run ros2 run ros_gz_bridge parameter_bridge "/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan"
  3. pixi run python read_scan.py

Drive the robot with drive_ros.py at the same time (add /cmd_vel to the
bridge) and watch the numbers change as it passes the box.
"""
import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


class ScanReader(Node):
    def __init__(self):
        super().__init__("scan_reader")
        self.create_subscription(LaserScan, "/scan", self.on_scan, 10)
        self.printed_info = False

    def distance_at(self, scan, angle_deg):
        """Distance measured by the ray pointing at angle_deg (0 = straight ahead, 90 = left)."""
        angle = math.radians(angle_deg)
        # Which ray in the list points closest to that angle?
        i = round((angle - scan.angle_min) / scan.angle_increment) % len(scan.ranges)
        d = scan.ranges[i]
        # inf = the ray hit nothing within range_max; nan = bad reading
        if math.isinf(d) or math.isnan(d) or d > scan.range_max:
            return None
        return d

    def on_scan(self, scan):
        # Print the scan's layout once, so you can see what you're working with
        if not self.printed_info:
            self.get_logger().info(
                f"frame={scan.header.frame_id}  rays={len(scan.ranges)}  "
                f"angles {math.degrees(scan.angle_min):.0f}..{math.degrees(scan.angle_max):.0f} deg  "
                f"step {math.degrees(scan.angle_increment):.2f} deg  "
                f"range {scan.range_min:.2f}..{scan.range_max:.1f} m"
            )
            self.printed_info = True

        def fmt(d):
            return "  --  " if d is None else f"{d:5.2f}m"

        front = self.distance_at(scan, 0)
        left = self.distance_at(scan, 90)
        back = self.distance_at(scan, 180)
        right = self.distance_at(scan, -90)

        # Closest thing in any direction
        valid = [(d, k) for k, d in enumerate(scan.ranges) if scan.range_min < d < scan.range_max]
        if valid:
            d, k = min(valid)
            ang = math.degrees(scan.angle_min + k * scan.angle_increment)
            closest = f"closest {d:.2f}m at {ang:+.0f} deg"
        else:
            closest = "nothing in range"

        self.get_logger().info(
            f"front {fmt(front)}  left {fmt(left)}  back {fmt(back)}  right {fmt(right)}  |  {closest}"
        )


def main():
    rclpy.init()
    node = ScanReader()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()