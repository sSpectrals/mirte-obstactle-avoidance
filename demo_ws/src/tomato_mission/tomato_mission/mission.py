"""Drive from 'source' to 'destination', check for an object, stay if found, else drive back.

Run on the robot, with the robot standing roughly on the source mark (this also starts Nav2):
    ros2 launch tomato_mission demo.launch.py
"""
import math
import time

import rclpy
import yaml
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from rclpy.signals import SignalHandlerOptions

from tomato_mission.object_detector import ObjectDetector
from tomato_mission.paths import LOCATIONS
from tomato_mission.start_pose import set_start_pose


def load_pose(name):
    with open(LOCATIONS) as f:
        locations = yaml.safe_load(f) or {}
    if name not in locations:
        raise SystemExit(f"No location '{name}' in {LOCATIONS}. "
                         f'Save it with: ros2 run tomato_mission save_location {name}')
    p = locations[name]
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.pose.position.x = float(p['position']['x'])
    pose.pose.position.y = float(p['position']['y'])
    pose.pose.orientation.z = float(p['orientation']['z'])
    pose.pose.orientation.w = float(p['orientation']['w'])
    return pose


def distance(a, b):
    return math.hypot(a.pose.position.x - b.pose.position.x,
                      a.pose.position.y - b.pose.position.y)


def drive_to(nav, pose, stop_within=None):
    nav.goToPose(pose)
    while not nav.isTaskComplete():
        feedback = nav.getFeedback()
        if stop_within and feedback and distance(feedback.current_pose, pose) < stop_within:
            # Stop early when youre close. Because the robot will try to rotate and bunch of stuff to EXACTLY match the pose but idc about that
            nav.cancelTask()
            return TaskResult.SUCCEEDED
    return nav.getResult()


def main():
    source, destination = load_pose('source'), load_pose('destination')
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)  
    nav = BasicNavigator(node_name='tomato_mission')
    detector = ObjectDetector()

    try:
        nav.waitUntilNav2Active(localizer='bt_navigator')
        started = set_start_pose(nav, source)
        if not started:
            raise RuntimeError(f'Could not set the start pose at {source.pose.position.x:.2f}, '
                               f'{source.pose.position.y:.2f}. Is the robot standing on the source mark?')

        nav.info('Driving to destination')
        if drive_to(nav, destination) != TaskResult.SUCCEEDED:
            nav.error('Could not reach the destination: stopping here')
        else:
            time.sleep(1)  # stand still before looking
            found = detector.look()
            if found:
                nav.info('Object found: staying here')
            else:
                nav.info('No object: driving back to source')
                if drive_to(nav, source, stop_within=0.10) == TaskResult.SUCCEEDED:
                    nav.info('Back at source')
    except RuntimeError as e:  # no start pose, or no lidar data
        nav.error(f'{e} Stopping here.')
    except KeyboardInterrupt:
        nav.cancelTask() 

    detector.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
