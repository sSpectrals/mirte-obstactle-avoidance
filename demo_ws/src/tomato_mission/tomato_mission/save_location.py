"""Save the robot's current position under a name.
    ros2 run tomato_mission save_location source
    ros2 run tomato_mission save_location destination
"""
import os
import sys
import time

import rclpy
import yaml
from rclpy.time import Time
from rclpy.utilities import remove_ros_args
from tf2_ros import Buffer, TransformListener

from tomato_mission.paths import LOCATIONS

ROBOT_FRAME = 'base_link'


def main():
    args = remove_ros_args(sys.argv)[1:]
    if len(args) != 1:
        print('usage: ros2 run tomato_mission save_location <name>   (e.g. source, destination)')
        return 1
    name = args[0]

    rclpy.init()
    node = rclpy.create_node('save_location')
    tf_buffer = Buffer()
    TransformListener(tf_buffer, node)
    # Wait for the robot's position on the map. Wait at least 1 s, so ROS also sees which
    # other nodes are running.
    start = time.monotonic()
    transform = None
    while time.monotonic() - start < 10.0:
        rclpy.spin_once(node, timeout_sec=0.1)
        if transform is None and tf_buffer.can_transform('map', ROBOT_FRAME, Time()):
            transform = tf_buffer.lookup_transform('map', ROBOT_FRAME, Time())
        if transform is not None and time.monotonic() - start > 1.0:
            break
    running = set(node.get_node_names())
    node.destroy_node()
    rclpy.shutdown()

    if 'slam_toolbox' in running:
        print('Mapping (slam_toolbox) is running, so this position would be in the map being '
              'made, not in the saved demo map.\n'
              'Stop mapping, start navigation (ros2 launch tomato_mission navigation.launch.py), '
              'then save again.')
        return 1
    if transform is None:
        print(f'No robot position on the map (no map -> {ROBOT_FRAME} transform). '
              'Is navigation running?')
        return 1

    t, q = transform.transform.translation, transform.transform.rotation

    # Save in the yaml file
    locations = {}
    if os.path.exists(LOCATIONS):
        with open(LOCATIONS) as f:
            locations = yaml.safe_load(f) or {}
    locations[name] = {
        'position': {'x': t.x, 'y': t.y, 'z': 0.0},
        'orientation': {'x': 0.0, 'y': 0.0, 'z': q.z, 'w': q.w},
    }
    os.makedirs(os.path.dirname(LOCATIONS), exist_ok=True)
    with open(LOCATIONS, 'w') as f:
        yaml.safe_dump(locations, f, sort_keys=False)

    print(f"Saved '{name}': x={t.x:.2f} y={t.y:.2f}, in {LOCATIONS}")
    print(f'Saved locations: {", ".join(locations)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
