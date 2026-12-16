"""Where the demo keeps its files: everything is inside ~/demo_ws/src/tomato_mission."""
import os

PACKAGE_DIR = os.path.expanduser('~/demo_ws/src/tomato_mission')  
LOCATIONS = os.path.join(PACKAGE_DIR, 'config', 'locations.yaml')   # 'source' and 'destination'
NAV_PARAMS = os.path.join(PACKAGE_DIR, 'config', 'nav2_params.yaml')
SLAM_PARAMS = os.path.join(PACKAGE_DIR, 'config', 'slam_params.yaml')
