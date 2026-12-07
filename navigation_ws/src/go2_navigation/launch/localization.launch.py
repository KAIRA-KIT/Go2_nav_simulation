"""Localize on a saved map with AMCL (Nav2's map_server + amcl).

Publishes /scan (sliced from the Velodyne cloud), /map and map -> odom. Use this
instead of slam.launch.py once a map has been saved, and start the sim with
publish_map_odom_tf:=false.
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
    params_file = LaunchConfiguration("params_file")
    map_yaml = LaunchConfiguration("map")

    declare_use_sim_time = DeclareLaunchArgument(
        "use_sim_time", default_value="true", description="Use the Gazebo clock"
    )
    declare_params_file = DeclareLaunchArgument(
        "params_file",
        default_value=os.path.join(pkg, "config", "nav2_params.yaml"),
        description="Nav2 parameters (map_server and amcl sections are used)",
    )
    declare_map = DeclareLaunchArgument(
        "map",
        default_value=os.path.join(pkg, "maps", "warehouse.yaml"),
        description="Map yaml file saved from slam.launch.py",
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

    localization = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory("nav2_bringup"), "launch", "localization_launch.py"
            )
        ),
        launch_arguments={
            "use_sim_time": use_sim_time,
            "params_file": params_file,
            "map": map_yaml,
        }.items(),
    )

    return LaunchDescription(
        [
            declare_use_sim_time,
            declare_params_file,
            declare_map,
            pointcloud_to_laserscan,
            localization,
        ]
    )
