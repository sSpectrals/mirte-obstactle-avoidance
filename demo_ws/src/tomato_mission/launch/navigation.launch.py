"""Start navigation with the demo's map and settings (Step 3 of the tutorial; demo.launch.py
includes it for Step 4).

    ros2 launch tomato_mission navigation.launch.py

Same nodes as the robot's mirte_navigation/launch/minimal_navigation_launch.py, with:
  - the demo's settings file, config/nav2_params.yaml (changes are listed at its top);
  - no debug logging for bt_navigator (it printed 'Received feedback for unknown goal'
    many times per second and cost CPU);
  - a 10 s instead of 4 s heartbeat timeout: when the robot's CPU is busy, a node can miss a
    few heartbeats, and the lifecycle manager then shut all of navigation down.
"""
from launch import LaunchDescription
from launch_ros.actions import Node

from tomato_mission.paths import NAV_PARAMS

NAV_NODES = ['map_server', 'amcl', 'planner_server', 'controller_server', 'bt_navigator']


def generate_launch_description():
    return LaunchDescription([
        # The robot's frames as navigation expects them.
        Node(package='tf2_ros', executable='static_transform_publisher', output='screen',
             arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'base_footprint']),
        Node(package='tf2_ros', executable='static_transform_publisher', output='screen',
             arguments=['0', '0', '0', '0', '0', '0', 'base_link', 'base_frame']),
        # Navigation drives on /cmd_vel; the wheels listen on /mirte_base_controller/cmd_vel.
        Node(package='topic_tools', executable='relay', output='screen',
             arguments=['/cmd_vel', '/mirte_base_controller/cmd_vel']),
        Node(package='topic_tools', executable='relay', output='screen',
             arguments=['/mirte_base_controller/odom', '/odom']),

        Node(package='nav2_map_server', executable='map_server', name='map_server',
             output='screen', parameters=[NAV_PARAMS]),
        Node(package='nav2_amcl', executable='amcl', name='amcl',
             output='screen', parameters=[NAV_PARAMS]),
        Node(package='nav2_planner', executable='planner_server', name='planner_server',
             output='screen', parameters=[NAV_PARAMS]),
        Node(package='nav2_controller', executable='controller_server', name='controller_server',
             output='screen', parameters=[NAV_PARAMS]),
        Node(package='nav2_bt_navigator', executable='bt_navigator', name='bt_navigator',
             output='screen', parameters=[NAV_PARAMS]),

        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager',
             name='lifecycle_manager_navigation', output='screen',
             parameters=[{'autostart': True, 'node_names': NAV_NODES, 'bond_timeout': 10.0}]),
    ])
