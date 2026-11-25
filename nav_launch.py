"""
Starts Nav2 for the robot in my_world.sdf.

  pixi run nav        (the task runs: ros2 launch nav_launch.py)

It does two things:
  1. Includes Nav2's navigation_launch.py, which starts the navigation nodes
     (planner, controller, behaviors, ...) with nav2_params.yaml.
  2. Starts the lifecycle manager, which configures and activates those nodes.
     navigation_launch.py no longer starts it by itself in Nav2 1.5.

Start Gazebo, the bridge, tf_map and tf_lidar first.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node

HERE = os.path.dirname(os.path.abspath(__file__))
PARAMS = os.path.join(HERE, "nav2_params.yaml")

# The nodes navigation_launch.py starts (Nav2 1.5.2), in activation order
NAV_NODES = [
    "controller_server",
    "smoother_server",
    "planner_server",
    "route_server",
    "behavior_server",
    "velocity_smoother",
    "collision_monitor",
    "bt_navigator",
    "waypoint_follower",
    "docking_server",
    "following_server",
]


def generate_launch_description():
    nav2_launch_dir = os.path.join(get_package_share_directory("nav2_bringup"), "launch")

    navigation = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(os.path.join(nav2_launch_dir, "navigation_launch.py")),
        launch_arguments={
            "use_sim_time": "True",
            "params_file": PARAMS,
            "use_keepout_zones": "False",
            "use_speed_zones": "False",
        }.items(),
    )

    lifecycle_manager = Node(
        package="nav2_lifecycle_manager",
        executable="lifecycle_manager",
        name="lifecycle_manager_navigation",
        output="screen",
        parameters=[{
            "use_sim_time": True,
            "autostart": True,      # configure + activate the nodes right away
            "node_names": NAV_NODES,
        }],
    )

    return LaunchDescription([navigation, lifecycle_manager])
