#!/usr/bin/env bash
set -e

EXPECTED_TOPICS=(
  /uav/state
  /ugv/state
  /perception/relative_pose_raw
  /estimation/relative_state
  /uav/control_setpoint
  /ugv/trajectory
  /rendezvous/reference
  /mission/state
  /network/status
)

TOPICS=$(ros2 topic list)
for topic in "${EXPECTED_TOPICS[@]}"; do
  if echo "$TOPICS" | grep -qF "$topic"; then
    echo "OK   $topic"
  else
    echo "MISS $topic"
    exit 1
  fi
done

echo "All core topics are present."
