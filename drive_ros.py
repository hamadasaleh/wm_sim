"""
ROS 2 (rclpy) version of drive.py.
Drives the blue robot around the red box and prints where the robot is.

Needs 3 terminals:
  1. pixi run gz sim -r my_world.sdf
  2. pixi run ros2 run ros_gz_bridge parameter_bridge \
       /cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist \
       /model/robot/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry
  3. pixi run python drive_ros.py
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry

ROUTE = [
    # forward, turn, seconds, what it does
    (1.0, 0.0, 2.0, "Forward"),
    (0.0, 0.5, 3.14, "Turn left"),
    (1.0, 0.0, 2.5, "Forward (move to the side of the box)"),
    (0.0, -0.5, 3.14, "Turn right"),
    (1.0, 0.0, 6.0, "Forward (pass the box)"),
    (0.0, -0.5, 3.14, "Turn right"),
    (1.0, 0.0, 2.5, "Forward (back to the middle line)"),
    (0.0, 0.5, 3.14, "Turn left"),
    (1.0, 0.0, 1.0, "Forward onto the goal"),
]


class Driver(Node):
    def __init__(self):
        super().__init__("driver")
        # Send speed commands to the robot
        self.cmd_pub = self.create_publisher(Twist, "/cmd_vel", 10)
        # Receive the robot's position from Gazebo
        self.create_subscription(Odometry, "/model/robot/odometry", self.on_odom, 10)

        self.step = -1
        self.step_end = self.now()
        self.x = self.y = 0.0
        self.create_timer(0.1, self.tick)  # runs 10 times per second

    def now(self):
        return self.get_clock().now().nanoseconds / 1e9

    def on_odom(self, msg):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y

    def tick(self):
        # Move to the next step of the route when the current one is over
        if self.now() >= self.step_end:
            self.step += 1
            if self.step >= len(ROUTE):
                self.cmd_pub.publish(Twist())  # all zeros = stop
                self.get_logger().info(f"Done. Robot is at x={self.x:.2f}, y={self.y:.2f}")
                raise SystemExit
            forward, turn, seconds, label = ROUTE[self.step]
            self.step_end = self.now() + seconds
            self.get_logger().info(f"{label}  (now at x={self.x:.2f}, y={self.y:.2f})")

        forward, turn, _, _ = ROUTE[self.step]
        msg = Twist()
        msg.linear.x = forward
        msg.angular.z = turn
        self.cmd_pub.publish(msg)


def main():
    rclpy.init()
    node = Driver()
    try:
        rclpy.spin(node)
    except (SystemExit, KeyboardInterrupt):
        pass
    finally:
        node.cmd_pub.publish(Twist())  # make sure the robot stops
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == "__main__":
    main()
