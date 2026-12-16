#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

source /opt/ros/humble/setup.bash
source "$ROOT_DIR/install/setup.bash"

wait_for_topic() {
  local topic="$1"
  shift
  if ! timeout 8 ros2 topic echo "$topic" --once "$@" >/dev/null 2>&1; then
    echo "FAIL $topic has no message" >&2
    exit 1
  fi
  echo "OK   $topic"
}

wait_for_topic /fmu/out/vehicle_local_position --qos-reliability best_effort
wait_for_topic /fmu/out/vehicle_status --qos-reliability best_effort
wait_for_topic /uav/state

STATE_TYPE=$(ros2 topic type /uav/state)
if [ "$STATE_TYPE" != "ag_interfaces/msg/UavState" ]; then
  echo "FAIL /uav/state type: $STATE_TYPE" >&2
  exit 1
fi
echo "OK   /uav/state type"

TOPIC_INFO=$(ros2 topic info /uav/state -v)
if ! grep -q "Publisher count: 1" <<<"$TOPIC_INFO"; then
  echo "FAIL /uav/state must have exactly one publisher" >&2
  echo "$TOPIC_INFO" >&2
  exit 1
fi
echo "OK   /uav/state publisher count = 1"

HZ_LOG="$(mktemp)"
trap 'rm -f "$HZ_LOG"' EXIT
timeout 8 ros2 topic hz --window 30 /uav/state >"$HZ_LOG" 2>&1 || true
HZ="$(awk '/average rate:/ {rate=$3} END {print rate}' "$HZ_LOG")"
if [ -z "$HZ" ] || ! awk -v rate="$HZ" 'BEGIN { exit !(rate >= 20.0) }'; then
  echo "FAIL /uav/state rate: ${HZ:-unavailable} Hz (expected >= 20 Hz)" >&2
  cat "$HZ_LOG" >&2
  exit 1
fi
echo "OK   /uav/state rate: $HZ Hz"

echo "PX4 to /uav/state link is available."
