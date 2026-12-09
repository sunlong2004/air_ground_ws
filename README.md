# air_ground_ws

空地异构无人系统实验平台的统一 ROS 2 工作区。

当前版本只提供系统集成底座：统一消息接口、按模块拆分的 Mock 节点、标准 Gazebo 世界、数据记录和验收脚本。A1/A2/A3/B1/B2/B3/C1/C2 的算法代码后续作为独立 ROS 2 包接入，不在本仓库重复实现。

## 目标环境

- Ubuntu 22.04
- ROS 2 Humble
- Gazebo Classic 11
- rosbag2

## 目录

```text
air_ground_ws/
  docs/
  scripts/
  src/
    ag_interfaces/
    ag_bringup/
    ag_sim_world/
```

## 构建

```bash
cd ~/air_ground_ws
source /opt/ros/humble/setup.bash
chmod +x scripts/*.sh
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## 启动方式

只启动 Mock 数据链：

```bash
ros2 launch ag_bringup mock_system.launch.py
```

启动标准 Gazebo 世界和 Mock 数据链：

```bash
ros2 launch ag_bringup sim_bringup.launch.py
```

启动包含真实模块的完整系统：

```bash
ros2 launch ag_bringup system.launch.py \
  use_mock_uav:=false \
  use_mock_ugv:=false \
  use_mock_perception:=false \
  use_mock_estimation:=false \
  use_external_modules:=true
```

## 模块接入规则

- 每个模块必须遵守 [接口规范](docs/interface_contract.md)。
- 每个真实模块单独放在自己的 ROS 2 包中。
- 真实模块通过 `ag_bringup/launch/modules.launch.py` 加入系统。
- 替换某个 Mock 时，同时关闭对应的 `use_mock_*` 参数，避免重复发布同名 topic。
- 模块接入前后都必须运行 `scripts/check_topics.sh` 和 `scripts/record_bag.sh`。

## 核心接口

| Topic | Message | Publisher | Rate |
|---|---|---|---|
| `/uav/state` | `ag_interfaces/msg/UavState` | A3 或 PX4 适配层 | ≥20 Hz |
| `/ugv/state` | `ag_interfaces/msg/UgvState` | B1 | ≥20 Hz |
| `/perception/relative_pose_raw` | `ag_interfaces/msg/RelativePoseRaw` | A1 | ≥20 Hz |
| `/estimation/relative_state` | `ag_interfaces/msg/RelativeState` | A2 | ≥20 Hz |
| `/uav/control_setpoint` | `ag_interfaces/msg/UavControlSetpoint` | A3 | ≥20 Hz |
| `/ugv/trajectory` | `ag_interfaces/msg/UgvTrajectory` | B1 | ≥10 Hz |
| `/rendezvous/reference` | `ag_interfaces/msg/RendezvousReference` | B2 | ≥10 Hz |
| `/mission/state` | `ag_interfaces/msg/MissionState` | B3 | ≥2 Hz |
| `/network/status` | `ag_interfaces/msg/NetworkStatus` | C2 | ≥1 Hz |

完整接口约定见 `docs/interface_contract.md`。

## 测试与记录

```bash
source /opt/ros/humble/setup.bash
source install/setup.bash

ros2 launch ag_bringup mock_system.launch.py
bash scripts/check_topics.sh
bash scripts/record_bag.sh P0_mock

