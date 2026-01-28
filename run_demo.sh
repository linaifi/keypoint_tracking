k#!/usr/bin/env bash
set -eo pipefail
# NOTE: we do NOT use `set -u` because ROS setup scripts may reference unset env vars

BAG_DEFAULT="/home/lina/Desktop/bagfiles17.12.2025/static-single-object/schardingerMilch"
BAG_PATH="${1:-$BAG_DEFAULT}"

echo "=== Panda vision grasp demo ==="
echo "Bag: $BAG_PATH"
echo

# Workspace root = two levels up from this script (repo/.. = src, ../.. = panda_ws)
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
WS_ROOT="$(cd "$SCRIPT_DIR/../.." && pwd)"

echo "Workspace: $WS_ROOT"
echo

# Source ROS + workspace (disable nounset behavior during sourcing just in case)
set +u
source /opt/ros/jazzy/setup.bash
set -u 2>/dev/null || true

cd "$WS_ROOT"

# Build if needed
if [ ! -f "$WS_ROOT/install/setup.bash" ]; then
  echo "[run_demo] No install/ found -> building workspace..."
  colcon build --symlink-install
else
  echo "[run_demo] install/ exists -> skipping build"
  echo "           (run 'rm -rf build install log' if you want a clean rebuild)"
fi

# Source overlay
set +u
source "$WS_ROOT/install/setup.bash"
set -u 2>/dev/null || true

echo
echo "[run_demo] Launching demo..."
ros2 launch panda_vision_grasp demo.launch.py "bag_path:=$BAG_PATH"

