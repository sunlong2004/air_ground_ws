#!/usr/bin/env bash
set -e

EXPERIMENT_ID=${1:-manual}
COMMIT=$(git rev-parse --short HEAD 2>/dev/null || echo "unknown")
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BAG_DIR="$HOME/.ag_bags/${EXPERIMENT_ID}_${TIMESTAMP}"

mkdir -p "$BAG_DIR"

ros2 bag record \
  -o "$BAG_DIR/rosbag2" \
  /uav/state \
  /ugv/state \
  /perception/relative_pose_raw \
  /estimation/relative_state \
  /uav/control_setpoint \
  /ugv/trajectory \
  /rendezvous/reference \
  /mission/state \
  /network/status \
  /tf \
  /tf_static

cat > "$BAG_DIR/metadata.yaml" <<EOF
experiment_id: ${EXPERIMENT_ID}
timestamp: ${TIMESTAMP}
git_commit: ${COMMIT}
EOF

echo "Recorded to: $BAG_DIR"
