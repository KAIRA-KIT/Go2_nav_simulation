"""Map the world with slam_toolbox (online async) from the Velodyne.

Publishes /scan (sliced from the Velodyne cloud) and map -> odom. Start the sim
with publish_map_odom_tf:=false so the placeholder transform does not compete.
Save the map afterwards with, for example:
    ros2 run nav2_map_server map_saver_cli -f <path>/maps/warehouse
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    pkg = get_package_share_directory("go2_navigation")
    use_sim_time = LaunchConfiguration("use_sim_time")
    slam_params_file = LaunchConfiguration("slam_params_file")

    declare_use_sim_time = DeclareLaunchArgument(
        "use_sim_time", default_value="true", description="Use the Gazebo clock"
    )
    declare_slam_params_file = DeclareLaunchArgument(
        "slam_params_file",
        default_value=os.path.join(pkg, "config", "slam_toolbox.yaml"),
        description="slam_toolbox parameters",
    )

    pointcloud_to_laserscan = Node(
        package="pointcloud_to_laserscan",
        executable="pointcloud_to_laserscan_node",
        name="pointcloud_to_laserscan",
        output="screen",
        parameters=[
            os.path.join(pkg, "config", "pointcloud_to_laserscan.yaml"),
            {"use_sim_time": use_sim_time},
        ],
        remappings=[("cloud_in", "/velodyne_points/points"), ("scan", "/scan")],
    )

    slam_toolbox = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("slam_toolbox"), "launch", "online_async_launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "slam_params_file": slam_params_file,
        }.items(),
    )

    return LaunchDescription(
        [
            declare_use_sim_time,
            declare_slam_params_file,
            pointcloud_to_laserscan,
            slam_toolbox,
        ]
    )
