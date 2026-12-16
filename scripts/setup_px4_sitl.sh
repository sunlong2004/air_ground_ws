#!/usr/bin/env bash
set -euo pipefail

PX4_DIR=${PX4_AUTOPILOT_DIR:-"$HOME/PX4-Autopilot"}

if [ ! -f "$PX4_DIR/Tools/setup/ubuntu.sh" ]; then
  echo "PX4-Autopilot was not found at: $PX4_DIR" >&2
  echo "Set PX4_AUTOPILOT_DIR to the real source directory." >&2
  exit 1
fi

cd "$PX4_DIR"
bash Tools/setup/ubuntu.sh

echo "PX4 SITL dependencies are installed."
