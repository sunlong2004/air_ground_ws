# ag_px4_bridge

`ag_px4_bridge` is the C3-owned boundary between PX4 and the unified
air-ground interface.

## Interface mapping

| PX4 topic | Unified topic | Direction |
|---|---|---|
| `/fmu/out/vehicle_local_position` | `/uav/state` | PX4 to system |
| `/fmu/out/vehicle_attitude` | `/uav/state` | PX4 to system |
| `/fmu/out/vehicle_status` | `/uav/state` | PX4 to system |
| `/fmu/out/battery_status` | `/uav/state` | PX4 to system |
| `/uav/control_setpoint` | `/fmu/in/trajectory_setpoint` | system to PX4 |
| internal heartbeat | `/fmu/in/offboard_control_mode` | system to PX4 |

The bridge converts PX4 NED/FRD data into ROS ENU/FLU data. The system side
always uses `world` ENU, metres, radians and metres per second.

## Safety defaults

- `control_enabled` defaults to `false`, so telemetry can be verified before
  any Offboard setpoint is sent.
- `auto_arm` defaults to `false`.
- `auto_offboard` defaults to `false`.
- `/uav/control_setpoint` older than `setpoint_timeout_s` is ignored.
- PX4 state older than `position_timeout_s` pauses `/uav/state` output.

## Run

Start PX4 SITL and Micro XRCE-DDS Agent first, then:

```bash
source /opt/ros/humble/setup.bash
source ~/air_ground_ws/install/setup.bash
ros2 launch ag_px4_bridge px4_bridge.launch.py
```

Control remains disabled. For an Offboard test after the full control chain is
verified:

```bash
ros2 launch ag_px4_bridge px4_bridge.launch.py \
  control_enabled:=true
ros2 service call /ag_px4_bridge/set_offboard std_srvs/srv/Trigger "{}"
ros2 service call /ag_px4_bridge/arm std_srvs/srv/Trigger "{}"
```
