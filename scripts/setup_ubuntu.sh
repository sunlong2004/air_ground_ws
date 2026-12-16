#!/usr/bin/env bash
set -e

sudo apt update || true
sudo apt install -y \
  git \
  curl \
  wget \
  python3-pip \
  software-properties-common \
  build-essential \
  cmake \
  pkg-config \
  lsb-release \
  terminator \
  htop \
  gnupg \
  open-vm-tools \
  open-vm-tools-desktop \
  openssh-server

sudo add-apt-repository universe -y
sudo apt update

sudo rm -f /usr/share/keyrings/ros-archive-keyring.gpg
TMP_GPG_DIR=$(mktemp -d)
gpg --homedir "$TMP_GPG_DIR" \
  --keyserver hkps://keyserver.ubuntu.com:443 \
  --recv-keys F42ED6FBAB17C654
gpg --homedir "$TMP_GPG_DIR" \
  --export F42ED6FBAB17C654 | \
  sudo tee /usr/share/keyrings/ros-archive-keyring.gpg > /dev/null
rm -rf "$TMP_GPG_DIR"
sudo chmod 644 /usr/share/keyrings/ros-archive-keyring.gpg

echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | \
  sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null

sudo apt update
sudo apt install -y ros-humble-desktop ros-dev-tools ros-humble-gazebo-ros-pkgs

if [ ! -e /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init
fi
rosdep update

grep -qxF 'source /opt/ros/humble/setup.bash' "$HOME/.bashrc" || \
  echo 'source /opt/ros/humble/setup.bash' >> "$HOME/.bashrc"

echo "ROS 2 Humble environment installed."
