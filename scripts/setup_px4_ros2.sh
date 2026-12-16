#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PX4_DIR=${PX4_AUTOPILOT_DIR:-"$HOME/PX4-Autopilot"}
PX4_MSGS_DIR="$ROOT_DIR/src/third_party/px4_msgs"
PX4_REPOS_FILE="$ROOT_DIR/third_party/px4_ros2.repos"
PIN_FILE="$ROOT_DIR/third_party/PX4-Autopilot.commit"

if [ ! -d "$PX4_DIR/msg" ]; then
  echo "PX4 source not found at: $PX4_DIR" >&2
  echo "Set PX4_AUTOPILOT_DIR to the real source directory." >&2
  exit 1
fi
if [ ! -f "$PX4_REPOS_FILE" ]; then
  echo "px4_msgs pin file not found: $PX4_REPOS_FILE" >&2
  exit 1
fi
if [ ! -f "$PIN_FILE" ]; then
  echo "PX4 version record not found: $PIN_FILE" >&2
  exit 1
fi

EXPECTED_COMMIT="$(tr -d '\r\n' < "$PIN_FILE")"
ACTUAL_COMMIT="$(git -C "$PX4_DIR" rev-parse HEAD)"
if [ "$ACTUAL_COMMIT" != "$EXPECTED_COMMIT" ]; then
  echo "PX4 commit mismatch." >&2
  echo "Expected: $EXPECTED_COMMIT" >&2
  echo "Actual:   $ACTUAL_COMMIT" >&2
  exit 1
fi

source /opt/ros/humble/setup.bash

if ! command -v vcs >/dev/null 2>&1; then
  echo "vcstool is required. Installing python3-vcstool..."
  sudo apt update
  sudo apt install -y python3-vcstool
fi

mkdir -p "$ROOT_DIR/src/third_party"
if [ -e "$PX4_MSGS_DIR" ] && [ ! -d "$PX4_MSGS_DIR/.git" ]; then
  mv "$PX4_MSGS_DIR" \
    "$ROOT_DIR/src/third_party/px4_msgs-backup-$(date +%Y%m%d_%H%M%S)"
fi
if [ ! -d "$PX4_MSGS_DIR/.git" ]; then
  vcs import "$ROOT_DIR/src/third_party" \
    < "$PX4_REPOS_FILE"
fi

PX4_MSGS_REV="$(
  PX4_REPOS_FILE="$PX4_REPOS_FILE" python3 -c \
    'import os,yaml; p=os.environ["PX4_REPOS_FILE"]; print(yaml.safe_load(open(p))["repositories"]["px4_msgs"]["version"])'
)"
git -C "$PX4_MSGS_DIR" fetch origin
git -C "$PX4_MSGS_DIR" checkout "$PX4_MSGS_REV"

if [ -f "$PX4_DIR/Tools/packaging/containers/prepare_context.sh" ]; then
  bash "$PX4_DIR/Tools/packaging/containers/prepare_context.sh" \
    --messages-only "$PX4_MSGS_DIR"
else
  rm -f "$PX4_MSGS_DIR"/msg/*.msg "$PX4_MSGS_DIR"/srv/*.srv
  cp "$PX4_DIR"/msg/*.msg "$PX4_MSGS_DIR"/msg/
  if [ -d "$PX4_DIR/msg/versioned" ]; then
    cp "$PX4_DIR"/msg/versioned/*.msg "$PX4_MSGS_DIR"/msg/
  fi
  cp "$PX4_DIR"/srv/*.srv "$PX4_MSGS_DIR"/srv/
fi

cd "$ROOT_DIR"
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install \
  --packages-select px4_msgs ag_interfaces ag_bringup ag_px4_bridge

echo "PX4 ROS 2 messages and ag_px4_bridge are built."
