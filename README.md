# Go2_nav_simulation

Gazebo simulation of the Unitree Go2 quadruped in a warehouse, controlled with ROS 2 Jazzy and running in a Docker container. The robot is driven by the CHAMP controller and carries an IMU, GPS, cameras and lidars; everything is visualized in RViz.

## Usage

![Go2 in the warehouse in Gazebo](docs/images/go2_gazebo.png)

### 1. Start the container

Run this on your PC, from the `Go2_nav_simulation` directory:

```bash
docker compose up -d
```

If the image has been built before, this only starts the container. Otherwise, it builds the image first and then starts the container. After the [Dockerfile](docker/Dockerfile) changes, for example when packages are added, rebuild the image with `docker compose up -d --build`.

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

This starts a [catmux](https://github.com/fmauch/catmux) session with four windows:

| Window | Name         | What it does                                                                                                  |
|--------|--------------|---------------------------------------------------------------------------------------------------------------|
| 1      | `simulation` | Runs Gazebo (without its window) with the warehouse world, spawns the Go2, starts the CHAMP controller and EKFs. |
| 2      | `slam`       | After 35 s, turns the Velodyne cloud into `/scan` and starts slam_toolbox mapping.                            |
| 3      | `nav`        | After 40 s, starts Nav2 and RViz with the navigation view.                                                    |
| 4      | `shell`      | A plain terminal for further work, for example keyboard teleoperation.                                        |

The session opens in the `simulation` window. To switch windows, press `Ctrl+PageUp` / `Ctrl+PageDown` or click a window name in the status bar.

Gazebo runs without its window; RViz opens with the `nav` window, about 40 seconds in and shows the robot, map, costmaps and planned path. The joint controllers are started about 20–30 seconds after the launch, so wait until the controller check has been printed before commanding the robot.

![Go2 and its lidar point clouds in RViz](docs/images/go2_rviz.png)

The launch commands are set in [`catmux/session.yaml`](catmux/session.yaml). To keep the simulation close to real time on a laptop, the session starts it like this:

```bash
ros2 launch unitree_go2_sim unitree_go2_launch.py publish_map_odom_tf:=false rviz:=false gui:=false disable_d455:=true disable_lidar_l1:=true disable_camera:=true
```

- `gui:=false` runs Gazebo without its window. Set `gui:=true` to see it.
- The D455, 4D Lidar L1 and mono camera are left out, because navigation does not use them and every camera or lidar is rendered on every frame. Drop a `disable_*` flag to get that sensor back.
- Keep the Velodyne on: SLAM, localization and Nav2 all depend on it.
- To run the simulation on its own, without SLAM or Nav2, leave out `publish_map_odom_tf:=false rviz:=false`.

See the [`unitree_go2_ros2` README](navigation_ws/src/unitree_go2_ros2/README.md) for all launch arguments, sensors and topics.

### 6. Drive the robot

In the `shell` window, start the keyboard teleoperation:

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

Keep the terminal focused and follow the key bindings printed by the node.

### 7. Build a map

While the session runs, slam_toolbox builds the map from the robot's start position. Drive slowly around the warehouse with the keyboard and watch the map grow in RViz. When it covers the area, save it from the `shell` window:

```bash
ros2 run nav2_map_server map_saver_cli -f ~/Go2_nav_simulation/navigation_ws/src/go2_navigation/maps/warehouse
```

### 8. Navigate

Click **Nav2 Goal** in the RViz toolbar, then click and drag on the map to set the goal position and heading. Nav2 plans a path and walks the Go2 there. This works while mapping too, so the robot can explore unmapped areas.

To navigate on the saved map instead of mapping, localize with AMCL: in the `slam` window, stop slam_toolbox with `Ctrl+C` and start:

```bash
colcon build --symlink-install --packages-select go2_navigation   # once, from navigation_ws, to install the saved map
ros2 launch go2_navigation localization.launch.py
```

AMCL starts localized at the spawn point. If the robot is elsewhere, use **2D Pose Estimate** in RViz to set its pose.

The SLAM, localization and Nav2 settings are in [`navigation_ws/src/go2_navigation/config`](navigation_ws/src/go2_navigation/config).

### 9. Shut down

1. Press `Ctrl+C` in the `simulation`, `slam` and `nav` windows to stop Gazebo, RViz and all ROS nodes.
2. Close every catmux window by typing `exit` in it.
3. Leave the container:

   ```bash
   exit
   ```

4. On your PC, from the `Go2_nav_simulation` directory, stop the container:

   ```bash
   docker compose stop
   ```
