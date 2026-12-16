"""Tell AMCL (the localization) that the robot stands at the source, and check that it took it."""
import math
import time

import rclpy
from geometry_msgs.msg import PoseWithCovarianceStamped
from rclpy.qos import DurabilityPolicy, QoSProfile, ReliabilityPolicy
from rclpy.time import Time
from std_srvs.srv import Empty

POSITION_STD = 0.10             # m: how far from the tape mark the robot may stand
HEADING_STD = math.radians(10)  # how far it may be turned away from the saved direction
MAX_OFFSET = 0.30               # m: AMCL's estimate must end up this close to the source
TIMEOUT = 30.0                  # s: keep sending the start pose this long
LIDAR_CHECKS = 10               # extra lidar-to-map comparisons while standing still


def offset(estimate, source):
    """Distance (m) between AMCL's estimate and the source."""
    a, b = estimate.pose.pose, source.pose
    distance = math.hypot(a.position.x - b.position.x, a.position.y - b.position.y)
    return distance


def spin_until(node, done, timeout):
    """Process messages until done() is true or timeout seconds have passed."""
    deadline = time.monotonic() + timeout
    while not done() and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.05)
    return done()


def set_start_pose(node, source):
    """Tell AMCL the robot is roughly at source."""
    latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL,
                         reliability=ReliabilityPolicy.RELIABLE)
    estimates = []  # AMCL's position estimates, newest last
    sub = node.create_subscription(PoseWithCovarianceStamped, '/amcl_pose',
                                   estimates.append, latched)
    pub = node.create_publisher(PoseWithCovarianceStamped, '/initialpose', 10)
    lidar_check = node.create_client(Empty, '/request_nomotion_update')
    try:
        start = PoseWithCovarianceStamped()
        start.header.frame_id = 'map' 
        start.pose.pose = source.pose
        start.pose.covariance[0] = POSITION_STD ** 2    # x
        start.pose.covariance[7] = POSITION_STD ** 2    # y
        start.pose.covariance[35] = HEADING_STD ** 2    # heading

        # 1. Send the start pose every second until AMCL answers with a position near the
        #    source.
        sent_at = node.get_clock().now()

        def newer():
            return bool(estimates) and Time.from_msg(estimates[-1].header.stamp) >= sent_at

        def answered():
            return newer() and offset(estimates[-1], source) <= MAX_OFFSET

        deadline = time.monotonic() + TIMEOUT
        while not answered() and time.monotonic() < deadline:
            pub.publish(start)
            spin_until(node, answered, 1.0)
        if not answered():
            return False

        # 2. Let AMCL compare the lidar with the map a few more times while the robot stands
        #    still. Normally it only does that after the robot has moved 10 cm.
        if lidar_check.wait_for_service(timeout_sec=2.0):
            for _ in range(LIDAR_CHECKS):
                count = len(estimates)
                lidar_check.call_async(Empty.Request())
                spin_until(node, lambda: len(estimates) > count, 1.0)  

        return offset(estimates[-1], source) <= MAX_OFFSET
    finally:
        node.destroy_subscription(sub)
        node.destroy_publisher(pub)
        node.destroy_client(lidar_check)
