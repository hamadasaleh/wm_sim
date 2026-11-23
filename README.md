# Gazebo + ROS 2 simulation (Lyrical + Gazebo Jetty, with pixi)

A blue robot drives around a red box to a green goal. The robot is controlled from Python through ROS 2.

```
drive_ros.py (ROS node)  ⇄  ROS 2  ⇄  ros_gz_bridge  ⇄  Gazebo
```

## Project files

```
project/
├── pixi.toml               pixi project: channels, packages, settings
├── my_world.sdf            the world: walled yard, red box, barrels, crates, goal
├── drive_ros.py            ROS 2 node that drives the robot and prints its position
└── models/
    └── robot/
        ├── model.config    robot name + which file to load
        └── model.sdf       the robot: body, wheels, 360° lidar, wheel controller
```

The world loads the robot with `<include><uri>model://robot</uri></include>`.
Gazebo finds it through `GZ_SIM_RESOURCE_PATH` (set in `pixi.toml`, see below).

## 1. Installation (one time only)

### Install pixi

```bash
curl -fsSL https://pixi.sh/install.sh | bash
```

Close the terminal and open a new one.

### Set the channels

In `pixi.toml`, the channels line must be (robostack-lyrical **first**):

```toml
channels = ["https://prefix.dev/robostack-lyrical", "https://prefix.dev/conda-forge"]
```

### Install the packages

```bash
pixi add ros-lyrical-ros-gz      # Gazebo Jetty + ROS-Gazebo bridge
pixi add ros-lyrical-ros-base    # ROS 2 tools (ros2 run, ros2 node...) + rclpy
```

### Environment settings in `pixi.toml`

Add this section to `pixi.toml`:

```toml
[activation.env]
GZ_SIM_RESOURCE_PATH = "$PIXI_PROJECT_ROOT/models"   # lets Gazebo find models/robot
LIBGL_ALWAYS_SOFTWARE = "1"                          # WSL only (see below)
```

- `GZ_SIM_RESOURCE_PATH`: tells Gazebo where `model://robot` is. Without it: `Unable to find uri[model://robot]`.
- `LIBGL_ALWAYS_SOFTWARE`: under WSL, Gazebo crashes with `OpenGL 3.3 is not supported` unless it uses software rendering. Not needed on a normal Linux install with working graphics.

### Check the install

```bash
pixi run gz sim -r empty.sdf
```

An empty grey world should open.

## 2. Running the simulation

Use **3 terminals**, each opened **in the project folder**. Start them **in this order**.

### Terminal 1: Gazebo

```bash
pixi run gz sim -r my_world.sdf
```

Wait until the yard with the robot, red box and green square is visible. Leave it running.

### Terminal 2: ROS ⇄ Gazebo bridge

Paste on **one line**:

```bash
pixi run ros2 run ros_gz_bridge parameter_bridge '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist' '/model/robot/odometry@nav_msgs/msg/Odometry[gz.msgs.Odometry' '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan'
```

- `/cmd_vel`: speed commands, ROS → Gazebo (`]`)
- `/model/robot/odometry`: robot position, Gazebo → ROS (`[`)
- `/scan`: lidar distances, Gazebo → ROS (`[`)

You should see three `Creating ... Bridge` lines. Leave it running.

### Terminal 3: the driver

```bash
pixi run python drive_ros.py
```

The robot drives around the box to the green square; the terminal prints each step and the robot's position.

## Run again / stop

- **Run again:** click **reset** (bottom left of Gazebo), then run Terminal 3 again. Terminals 1 and 2 can stay open.
- **Stop everything:** `Ctrl+C` in each terminal.

## Troubleshooting

| Problem | Fix |
|---|---|
| Gazebo crashes with `OpenGL 3.3 is not supported` (WSL) | Add `LIBGL_ALWAYS_SOFTWARE = "1"` (see environment settings) |
| `Unable to find uri[model://robot]` / no robot in the world | Add `GZ_SIM_RESOURCE_PATH` (see environment settings) |
| `ros2: invalid choice: 'run'` | `pixi add ros-lyrical-ros-base` |
| Terminal goes to a `::` / continuation line after Enter | `Ctrl+C`, then paste the command on one line with no `\` |
| Robot doesn't move | Gazebo paused (press ▶) or bridge in Terminal 2 not running |

## Useful commands

```bash
pixi run ros2 node list                          # running ROS nodes
pixi run ros2 topic list                         # ROS topics
pixi run ros2 topic echo /model/robot/odometry   # live robot position
pixi run ros2 topic hz /scan                     # lidar messages per second (~10)
pixi run ros2 topic echo /scan --once            # one lidar scan
```
