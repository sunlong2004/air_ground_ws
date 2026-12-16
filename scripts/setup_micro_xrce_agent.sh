#!/usr/bin/env bash
set -euo pipefail

WS_DIR=${MICRO_XRCE_WS:-"$HOME/micro_xrce_ws"}
AGENT_DIR="$WS_DIR/src/Micro-XRCE-DDS-Agent"
AGENT_TAG=v2.4.2

sudo apt update
sudo apt install -y git cmake build-essential libasio-dev libtinyxml2-dev

mkdir -p "$WS_DIR/src"

if [ ! -d "$AGENT_DIR/.git" ]; then
  git clone --depth 1 --branch "$AGENT_TAG" \
    --recurse-submodules --shallow-submodules \
    https://github.com/eProsima/Micro-XRCE-DDS-Agent.git \
    "$AGENT_DIR"
else
  CURRENT_TAG="$(git -C "$AGENT_DIR" describe --tags --exact-match HEAD 2>/dev/null || true)"
  if [ "$CURRENT_TAG" != "$AGENT_TAG" ]; then
    git -C "$AGENT_DIR" fetch --depth 1 origin \
      "refs/tags/$AGENT_TAG:refs/tags/$AGENT_TAG"
    git -C "$AGENT_DIR" checkout "$AGENT_TAG"
  fi
fi
git -C "$AGENT_DIR" submodule update --init --recursive --depth 1

source /opt/ros/humble/setup.bash
cd "$WS_DIR"
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install --packages-select microxrcedds_agent
source install/setup.bash

command -v MicroXRCEAgent
echo "Micro XRCE-DDS Agent workspace ready: $WS_DIR"
