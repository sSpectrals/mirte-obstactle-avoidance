"""Check with the lidar whether there is an object in front of the robot.
"""
import time
import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import LaserScan

SCAN_TOPIC = '/scan'


# basically to prevent lidar seeing the robot or walls (not the object)

# Search box, in metres.
FAR =  0.15       # distance in front of the robot
HALF_WIDTH = 0.6           # 60 cm wide
MIN_POINTS = 3              # a few, so one wrong reading isn't an object like lider noise on the map

class ObjectDetector(Node):

    def __init__(self):
        super().__init__('object_detector')

    def look(self, timeout_sec=2.0):
        """Look at one new lidar scan. """
        scan = self.wait_for_scan(timeout_sec)

        distances = []
        for i, r in enumerate(scan.ranges):
            if not scan.range_min < r < scan.range_max:
                continue
            angle = scan.angle_min + i * scan.angle_increment
            ahead = r * math.cos(angle) - 0.08 
            left  = r * math.sin(angle)
            if 0.0 <= ahead <= FAR and abs(left) <= HALF_WIDTH:
                distances.append(ahead)

        return len(distances) >= MIN_POINTS

    def wait_for_scan(self, timeout_sec):
        """Wait for one lidar scan."""
        scans = []
        sub = self.create_subscription(LaserScan, SCAN_TOPIC, scans.append,
                                       qos_profile_sensor_data)
        deadline = time.monotonic() + timeout_sec
        while time.monotonic() < deadline and not scans:
            rclpy.spin_once(self, timeout_sec=0.1)
        self.destroy_subscription(sub)
        
        if not scans:
            raise RuntimeError('No lidar data on /scan. Is the lidar running?')

        return scans[-1]


def main():
    """Print every second whether an object is in front of the robot, until Ctrl+C."""
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    detector = ObjectDetector()
    try:
        while rclpy.ok():
            found = detector.look()
            detector.get_logger().info(f'{"OBJECT FOUND" if found else "nothing"}')
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    except RuntimeError as e:
        detector.get_logger().error(str(e))
    detector.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()