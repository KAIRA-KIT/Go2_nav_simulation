"""Nav2 path planning and following for the Go2, plus RViz with the Nav2 panel.

Needs map -> odom and /map from either slam.launch.py (navigate while mapping)
or localization.launch.py (navigate on a saved map). Send goals with
"Nav2 Goal" in RViz.

Starts only the Nav2 servers that the default navigate_to_pose and
navigate_through_poses behavior trees use. nav2_bringup's navigation_launch.py
also starts the smoother, route, waypoint and docking servers, which this
robot does not use; on a laptop that also runs Gazebo, every extra node costs
CPU, if only to process /clock.

Velocity commands: controller and behaviors -> cmd_vel_nav -> velocity_smoother
-> cmd_vel_smoothed -> collision_monitor -> cmd_vel -> CHAMP.
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, SetEnvironmentVariable
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("go2_navigation")
    use_sim_time = LaunchConfiguration("use_sim_time")
    params_file = LaunchConfiguration("params_file")
    log_level = LaunchConfiguration("log_level")

    declare_use_sim_time = DeclareLaunchArgument(
        "use_sim_time", default_value="true", description="Use the Gazebo clock"
    )
    declare_params_file = DeclareLaunchArgument(
        "params_file",
        default_value=os.path.join(pkg, "config", "nav2_params.yaml"),
        description="Nav2 parameters",
    )
    declare_rviz = DeclareLaunchArgument(
        "rviz", default_value="true", description="Launch RViz with the navigation view"
    )
    declare_log_level = DeclareLaunchArgument(
        "log_level", default_value="info", description="Log level of the Nav2 nodes"
    )

    params = [params_file, {"use_sim_time": use_sim_time}]
    args = ["--ros-args", "--log-level", log_level]

    def nav2_node(package, executable, remappings=()):
        return Node(
            package=package,
            executable=executable,
            name=executable,
            output="screen",
            parameters=params,
            arguments=args,
            remappings=list(remappings),
        )

    lifecycle_nodes = [
        "controller_server",
        "planner_server",
        "behavior_server",
        "velocity_smoother",
        "collision_monitor",
        "bt_navigator",
    ]

    nav2_nodes = [
        nav2_node("nav2_controller", "controller_server", [("cmd_vel", "cmd_vel_nav")]),
        nav2_node("nav2_planner", "planner_server"),
        nav2_node("nav2_behaviors", "behavior_server", [("cmd_vel", "cmd_vel_nav")]),
        nav2_node("nav2_velocity_smoother", "velocity_smoother", [("cmd_vel", "cmd_vel_nav")]),
        nav2_node("nav2_collision_monitor", "collision_monitor"),
        nav2_node("nav2_bt_navigator", "bt_navigator"),
        Node(
            package="nav2_lifecycle_manager",
            executable="lifecycle_manager",
            name="lifecycle_manager_navigation",
            output="screen",
            arguments=args,
            parameters=[
                {"use_sim_time": use_sim_time},
                {"autostart": True},
                {"node_names": lifecycle_nodes},
            ],
        ),
    ]

    rviz = Node(
        package="rviz2",
        executable="rviz2",
        name="rviz2",
        arguments=["-d", os.path.join(pkg, "rviz", "navigation.rviz")],
        parameters=[{"use_sim_time": use_sim_time}],
        condition=IfCondition(LaunchConfiguration("rviz")),
    )

    return LaunchDescription(
        [
            # Print Nav2 logs line by line, not in buffered chunks
            SetEnvironmentVariable("RCUTILS_LOGGING_BUFFERED_STREAM", "1"),
            declare_use_sim_time,
            declare_params_file,
            declare_rviz,
            declare_log_level,
            *nav2_nodes,
            rviz,
        ]
    )
