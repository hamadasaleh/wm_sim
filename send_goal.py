"""
Sends one goal to Nav2 and reports whether the robot got there.

Run after Gazebo, the bridge, the two tf tasks and Nav2 are all up:
  pixi run python send_goal.py            # default goal below
  pixi run python send_goal.py 9.0 0.0    # or give x y in metres

Coordinates are in the map frame, which (for now) is the same as odom:
(0, 0) is where the robot started, +x is the way it was facing at start,
+y is to its left.
"""
import sys

import rclpy
from rclpy.parameter import Parameter
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult

# The green goal pad in my_world.sdf is at x=10, y=0, and the robot starts at
# x=0 facing +x, so the goal is 10 m straight ahead of the start.
GOAL_X, GOAL_Y = 10.0, 0.0


def main():
    x = float(sys.argv[1]) if len(sys.argv) > 2 else GOAL_X
    y = float(sys.argv[2]) if len(sys.argv) > 2 else GOAL_Y

    rclpy.init()
    nav = BasicNavigator()
    nav.set_parameters([Parameter("use_sim_time", value=True)])

    # 'robot_localization' tells it not to wait for AMCL, which we don't run
    nav.waitUntilNav2Active(localizer="robot_localization")

    goal = PoseStamped()
    goal.header.frame_id = "map"
    goal.header.stamp = nav.get_clock().now().to_msg()
    goal.pose.position.x = x
    goal.pose.position.y = y
    goal.pose.orientation.w = 1.0  # face +x at the end

    start = nav.get_clock().now()
    nav.goToPose(goal)

    i = 0
    while not nav.isTaskComplete():
        i += 1
        fb = nav.getFeedback()
        if fb and i % 10 == 0:
            nav.get_logger().info(
                f"distance remaining {fb.distance_remaining:5.2f} m, "
                f"recoveries {fb.number_of_recoveries}"
            )

    seconds = (nav.get_clock().now() - start).nanoseconds / 1e9
    result = nav.getResult()
    if result == TaskResult.SUCCEEDED:
        nav.get_logger().info(f"SUCCEEDED in {seconds:.1f} s (sim time)")
    else:
        code, msg = nav.getTaskError()
        nav.get_logger().info(f"{result.name} after {seconds:.1f} s: error {code} {msg}")

    nav.destroy_node()
    rclpy.try_shutdown()


if __name__ == "__main__":
    main()