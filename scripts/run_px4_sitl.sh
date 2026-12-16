#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
MICRO_WS_DIR=${MICRO_XRCE_WS:-"$HOME/micro_xrce_ws"}
PX4_DIR=${PX4_AUTOPILOT_DIR:-"$HOME/PX4-Autopilot"}
DDS_PORT=${PX4_UXRCE_DDS_PORT:-8888}
AGENT_PID=""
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

source /opt/ros/humble/setup.bash
if [ ! -f "$MICRO_WS_DIR/install/setup.bash" ]; then
  echo "Micro XRCE-DDS Agent workspace is missing: $MICRO_WS_DIR" >&2
  echo "Run scripts/setup_micro_xrce_agent.sh first." >&2
  exit 1
fi
source "$MICRO_WS_DIR/install/setup.bash"

if ! command -v MicroXRCEAgent >/dev/null 2>&1; then
  echo "MicroXRCEAgent is missing from: $MICRO_WS_DIR" >&2
  exit 1
fi

export PX4_UXRCE_DDS_PORT="$DDS_PORT"

cleanup() {
  if [ -n "$AGENT_PID" ] && kill -0 "$AGENT_PID" 2>/dev/null; then
    kill "$AGENT_PID" 2>/dev/null || true
    wait "$AGENT_PID" 2>/dev/null || true
  fi
}
trap cleanup EXIT INT TERM

if ! pgrep -x MicroXRCEAgent >/dev/null 2>&1; then
  MicroXRCEAgent udp4 -p "$DDS_PORT" &
  AGENT_PID=$!
  sleep 1
fi

cd "$PX4_DIR"
make px4_sitl gazebo-classic
