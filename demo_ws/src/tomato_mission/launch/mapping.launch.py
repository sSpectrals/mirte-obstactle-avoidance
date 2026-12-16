"""Make a map for the demo (Step 2 of the tutorial).

    ros2 launch tomato_mission mapping.launch.py

Same as the robot's mirte_navigation/launch/minimal_slam_launch.py, but with the demo's
mapping settings (config/slam_params.yaml), which ignore the robot's own parts.
"""
from launch import LaunchDescription
from launch_ros.actions import Node

from tomato_mission.paths import SLAM_PARAMS


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='slam_toolbox',
            executable='sync_slam_toolbox_node',
            name='slam_toolbox',
            output='screen',
            parameters=[SLAM_PARAMS],
        ),
        # The robot's frames as navigation expects them.
        Node(package='tf2_ros', executable='static_transform_publisher', output='screen',
             arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'base_footprint']),
        Node(package='tf2_ros', executable='static_transform_publisher', output='screen',
             arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'base_frame']),
        # Wheel odometry on /odom.
        Node(package='topic_tools', executable='relay', output='screen',
             arguments=['/mirte_base_controller/odom', '/odom']),
    ])
