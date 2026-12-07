ARG UBUNTU_VERSION=24.04
FROM ubuntu:${UBUNTU_VERSION} AS sim

ARG ROS_DISTRO=jazzy
ARG ROS_PACKAGE=desktop
ARG DEBIAN_FRONTEND=noninteractive

ENV ROS_DISTRO=${ROS_DISTRO} \
    LANG=en_US.UTF-8 \
    LC_ALL=en_US.UTF-8

RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl git locales \
    && locale-gen en_US.UTF-8 \
    && curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg \
    && echo "deb [signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
        > /etc/apt/sources.list.d/ros2.list \
    && apt-get update && apt-get install -y --no-install-recommends \
        ros-${ROS_DISTRO}-${ROS_PACKAGE} ros-${ROS_DISTRO}-control-msgs \
        python3-pip python3-colcon-common-extensions \
        build-essential cmake zsh tmux libgl1 \
    && rm -rf /var/lib/apt/lists/*

RUN pip3 install --break-system-packages mujoco catmux

# Go2 simulation: Gazebo Harmonic, ros2_control, localization, robot description,
# teleop, and the Mesa drivers needed for rendering through /dev/dri
RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-${ROS_DISTRO}-ros-gz-sim \
        ros-${ROS_DISTRO}-ros-gz-bridge \
        ros-${ROS_DISTRO}-ros-gz-interfaces \
        ros-${ROS_DISTRO}-gz-ros2-control \
        ros-${ROS_DISTRO}-ros2-control \
        ros-${ROS_DISTRO}-ros2-controllers \
        ros-${ROS_DISTRO}-robot-localization \
        ros-${ROS_DISTRO}-robot-state-publisher \
        ros-${ROS_DISTRO}-joint-state-publisher \
        ros-${ROS_DISTRO}-joint-state-publisher-gui \
        ros-${ROS_DISTRO}-xacro \
        ros-${ROS_DISTRO}-urdf \
        ros-${ROS_DISTRO}-realsense2-description \
        ros-${ROS_DISTRO}-rviz2 \
        ros-${ROS_DISTRO}-teleop-twist-keyboard \
        libgl1-mesa-dri libegl1 libegl-mesa0 \
    && rm -rf /var/lib/apt/lists/*

# SLAM and navigation: slam_toolbox for mapping, Nav2 for localization (AMCL)
# and path following, pointcloud_to_laserscan to turn the Velodyne cloud into /scan
RUN apt-get update && apt-get install -y --no-install-recommends \
        ros-${ROS_DISTRO}-navigation2 \
        ros-${ROS_DISTRO}-nav2-bringup \
        ros-${ROS_DISTRO}-slam-toolbox \
        ros-${ROS_DISTRO}-pointcloud-to-laserscan \
    && rm -rf /var/lib/apt/lists/*

# zsh as login shell so catmux/tmux panes use it
RUN usermod -s /usr/bin/zsh ubuntu
USER ubuntu
WORKDIR /home/ubuntu

# Source ROS (and the workspace, once built) in every shell. Having a .zshrc
# also stops zsh from opening its first-run setup wizard.
RUN printf '%s\n' \
        'source /opt/ros/${ROS_DISTRO}/setup.zsh' \
        'ws=$HOME/Go2_nav_simulation/navigation_ws' \
        '[[ -f $ws/install/setup.zsh ]] && source $ws/install/setup.zsh' \
        > /home/ubuntu/.zshrc
