"""Run the demo: navigation plus the mission (Step 4 of the tutorial).

    ros2 launch tomato_mission demo.launch.py

Starts everything in navigation.launch.py and the mission node. The mission waits until
navigation is active.
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    navigation = os.path.join(get_package_share_directory('tomato_mission'),
                              'launch', 'navigation.launch.py')
    return LaunchDescription([
        IncludeLaunchDescription(PythonLaunchDescriptionSource(navigation)),
        Node(package='tomato_mission', executable='tomato_mission', output='screen'),
    ])
