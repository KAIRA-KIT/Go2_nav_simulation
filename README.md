# Go2_nav_simulation

Gazebo simulation of the Unitree Go2 quadruped in a warehouse, controlled with ROS 2 Jazzy and running in a Docker container. The robot is driven by the CHAMP controller and carries an IMU, GPS, cameras and lidars; everything is visualized in RViz.

## Usage

![Go2 in the warehouse in Gazebo](docs/images/go2_gazebo.png)

### 1. Start the container

Run this on your PC, from the `Go2_nav_simulation` directory:

```bash
docker compose up -d
```

If the image has been built before, this only starts the container. Otherwise, it builds the image first and then starts the container.

Look up the name of the running container:

```bash
docker ps
```

### 2. Allow the container to open windows

Run this on your PC, **outside** the container, so that Gazebo and RViz can be displayed:

```bash
xhost +local:docker
```

### 3. Enter the container

```bash
docker exec -it <container_name> zsh
# Example:
# docker exec -it go2_nav_simulation-ur_mujoco-1 zsh
```

### 4. Build the ROS 2 workspace

Run these **inside** the container:

```bash
cd ~/Go2_nav_simulation/navigation_ws
source /opt/ros/jazzy/setup.zsh
colcon build --symlink-install
```

### 5. Start the simulation

Make the start script executable, then run it from `navigation_ws`:

```bash
chmod +x /home/ubuntu/Go2_nav_simulation/navigation_ws/scripts/start_sim.zsh
./scripts/start_sim.zsh
```

This starts a [catmux](https://github.com/fmauch/catmux) session with two windows:

| Window | Name         | What it does                                                                                                  |
|--------|--------------|---------------------------------------------------------------------------------------------------------------|
| 1      | `simulation` | Launches Gazebo with the warehouse world, spawns the Go2, starts the CHAMP controller, EKFs and RViz.         |
| 2      | `shell`      | A plain terminal for further work, for example keyboard teleoperation.                                        |

The session opens in the `simulation` window. To switch windows, press `Ctrl+PageUp` / `Ctrl+PageDown` or click a window name in the status bar.

Gazebo and RViz open automatically. The joint controllers are started about 20–30 seconds after the launch, so wait until the controller check has been printed before commanding the robot.

![Go2 and its lidar point clouds in RViz](docs/images/go2_rviz.png)

The launch command is set in [`catmux/session.yaml`](catmux/session.yaml). Launch arguments can be appended to it, for example to leave out sensors that are heavy to simulate:

```bash
ros2 launch unitree_go2_sim unitree_go2_launch.py disable_velodyne_lidar:=true disable_d455:=true
```

See the [`unitree_go2_ros2` README](navigation_ws/src/unitree_go2_ros2/README.md) for all launch arguments, sensors and topics.

### 6. Drive the robot

In the `shell` window, start the keyboard teleoperation:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Keep the terminal focused and follow the key bindings printed by the node.

### 7. Shut down

1. Press `Ctrl+C` in the `simulation` window to stop Gazebo, RViz and all ROS nodes.
2. Close every catmux window by typing `exit` in it.
3. Leave the container:

   ```bash
   exit
   ```

4. On your PC, from the `Go2_nav_simulation` directory, stop the container:

   ```bash
   docker compose stop
   ```
