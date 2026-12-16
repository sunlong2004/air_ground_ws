#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
PX4_DIR=${PX4_AUTOPILOT_DIR:-"$HOME/PX4-Autopilot"}
PIN_FILE="$ROOT_DIR/third_party/PX4-Autopilot.commit"

if [ ! -f "$PX4_DIR/Makefile" ]; then
  echo "PX4 source not found at: $PX4_DIR" >&2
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

git -C "$PX4_DIR" submodule sync --recursive
git -C "$PX4_DIR" submodule update --init --recursive --jobs 4

cd "$PX4_DIR"
DONT_RUN=1 make px4_sitl gazebo-classic

echo "PX4 Gazebo Classic SITL build completed."
