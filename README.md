# Obstacle avoidance with Mirte Master

`tomato_mission`* is a package for the Mirte Master robot. The robot:

1. starts on a **source** mark,
2. drives to a **destination** with Nav2, steering around obstacles it sees with its lidar,
3. checks with the lidar whether there is an object in front of it,
4. **stays** if it found one, or **drives back** to the source if it didn't.

```
source ──Nav2──▶ destination ──▶ object in front?
                                   ├─ yes → stay
                                   └─ no  → Nav2 back to source
```

*the name tomato mission comes from our group project "placing tomato's". We wanted to use that as an object but its kinda small and detecting any kind of object with depth is better than only red objects.

## Contents

```
tomato_mission/
├── launch/
│   ├── mapping.launch.py      # Step 2: make a map (slam_toolbox)
│   ├── navigation.launch.py   # Step 3: Nav2 with the demo map
│   └── demo.launch.py         # Step 4: Nav2 + the mission
├── tomato_mission/
│   ├── mission.py             # the mission (source → destination → look → stay/return)
│   ├── object_detector.py     # lidar check: is something in front of the robot?
│   ├── start_pose.py          # tells AMCL the robot is standing on the source mark
│   ├── save_location.py       # saves the robot's current pose as 'source' / 'destination'
│   └── paths.py               # where the config files are
├── config/
│   ├── nav2_params.yaml       # Nav2 settings
│   ├── slam_params.yaml       # mapping settings
│   └── locations.yaml         # saved 'source' and 'destination' poses
└── maps/
    ├── demo_map.pgm
    └── demo_map.yaml
```

* The config files are barely changed and are just from the other mirte packages. Put them here incase we needed to change them then we can do it within the same package.


## Step 1: Build

```bash
cd ~/demo_ws
colcon build --packages-select tomato_mission
source install/setup.bash
```

## Launch files

| Launch file | Step | What it starts |
|---|---|---|
| `mapping.launch.py` | 2 | `slam_toolbox` with `config/slam_params.yaml`, the `base_link` → `base_footprint` / `base_frame` transforms, and a relay from `/mirte_base_controller/odom` to `/odom`. |
| `navigation.launch.py` | 3 | Nav2 (`map_server`, `amcl`, `planner_server`, `controller_server`, `bt_navigator`, `lifecycle_manager`) with `config/nav2_params.yaml`, the same transforms, and relays `/cmd_vel` → `/mirte_base_controller/cmd_vel` and `/mirte_base_controller/odom` → `/odom`. |
| `demo.launch.py` | 4 | Everything in `navigation.launch.py`, plus the `tomato_mission` node. |


### Step 2: Make a map

The map's origin (0, 0) is where mapping starts, so the source ends up
at (0, 0).

```bash
ros2 launch tomato_mission mapping.launch.py
```

Drive the robot slowly around the area with a keyboard (`teleop_twist_keyboard`). When the map looks complete, save it over the demo map

```bash
ros2 run nav2_map_server map_saver_cli -f ~/demo_ws/src/tomato_mission/maps/demo_map
```

Then stop mapping (Ctrl+C).

### Step 3: Start navigation and save the locations

```bash
ros2 launch tomato_mission navigation.launch.py
```

AMCL starts out assuming the robot is at (0, 0), i.e. on the source mark. With the robot on the
mark, save it, then move the robot to the destination and save that:

```bash
ros2 run tomato_mission save_location source
# move the robot to the destination
ros2 run tomato_mission save_location destination
```

The poses are written to `config/locations.yaml`

### Step 4: Run the demo

Put the robot on the source mark, and run:

```bash
ros2 launch tomato_mission demo.launch.py
```

This starts navigation and the mission. The mission waits for Nav2 to be active, so you don't
have to start them separately.

## Navigation

We use the Nav2 library for path finding because mirte already comes with it 
(`mirte_navigation`), so we could start from its settings. `config/nav2_params.yaml` is a copy
of the robot's `minimal_nav2_params.yaml`, kept in this package so everything is in one
workspace.

How the pieces fit together:

- **Localization:** `amcl` compares the lidar scan with the saved map to estimate where the
  robot is.
- **Path planning:** `planner_server` uses the NavFn planner on the global costmap.
- **Obstacle avoidance:** both costmaps have an obstacle layer fed by `/scan`, so things that
  aren't on the map (people, boxes) are marked as obstacles and the path is re-planned around
  them. Obstacles are inflated by 0.45 m, around a robot radius of 0.22 m. Lidar readings
  closer than 0.30 m are ignored, so the robot doesn't see its own body.


### Driving back

On the way back to the source, the mission should cancel the Nav2 goal once the robot is within
10 cm of the source. Without that, Nav2 keeps rotating and adjusting to match the saved pose
exactly, which we don't need.

## Object detection

Object detection uses the lidar only (`object_detector.py`). After reaching the destination,
the robot waits 1 s to stand still, then takes one new scan from `/scan` and keeps the points
that fall inside a box in front of it:

| Setting | Value | Meaning |
|---|---|---|
| `FAR` | 0.15 m | how far ahead the box reaches |
| `HALF_WIDTH` | 0.6 m | how far left and right the box reaches |
| `MIN_POINTS` | 3 | points needed in the box to count as an object (to avoid random noise data) |

The forward distance is measured from 8 cm in front of the lidar. The box is kept small so the
check doesn't pick up walls or other things that are on the map, and at least 3 points are
needed so that a single noisy reading doesn't count as an object.


To test the detector on its own, run:

```bash
ros2 run tomato_mission check_object
```

It prints `OBJECT FOUND` or `nothing` twice a second until you press Ctrl+C.
