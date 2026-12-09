# 空地系统统一接口规范 V1.0

本文件是模块接入 `air_ground_ws` 的强制接口合同。

## 坐标和单位

| 项目 | 约定 |
|---|---|
| 世界坐标 | `world`，默认 ENU |
| 地图坐标 | `map` |
| UGV 里程计 | `odom` |
| UAV 机体系 | `uav/base_link` |
| UGV 车体系 | `ugv/base_link` |
| UAV 相机 | `uav/camera` |
| UGV 起降板 | `ugv/landing_pad` |
| 位置 | m |
| 速度 | m/s |
| 角度 | rad |
| 时间 | `std_msgs/Header.stamp` |

## 核心话题

| Topic | 类型 | 发布模块 | 目标频率 |
|---|---|---|---|
| `/uav/state` | `ag_interfaces/msg/UavState` | A3 或 UAV 适配层 | 20 Hz |
| `/ugv/state` | `ag_interfaces/msg/UgvState` | B1 或 UGV 适配层 | 20 Hz |
| `/perception/relative_pose_raw` | `ag_interfaces/msg/RelativePoseRaw` | A1 | 20 Hz |
| `/estimation/relative_state` | `ag_interfaces/msg/RelativeState` | A2 | 20 Hz |
| `/uav/control_setpoint` | `ag_interfaces/msg/UavControlSetpoint` | A3 | 20 Hz |
| `/ugv/trajectory` | `ag_interfaces/msg/UgvTrajectory` | B1 | 10 Hz |
| `/rendezvous/reference` | `ag_interfaces/msg/RendezvousReference` | B2 | 10 Hz |
| `/mission/state` | `ag_interfaces/msg/MissionState` | B3 | 2 Hz |
| `/network/status` | `ag_interfaces/msg/NetworkStatus` | C2 | 1 Hz |

## QoS

- 状态、参考和任务 topic 使用 `reliable`、`volatile`、depth 10。
- 图像和高频点云可以使用 `best_effort`。
- 所有模块必须使用消息中的时间戳，不允许用接收时间替代采集时间。

## 模块替换方式

真实模块接入时：

1. 保持 topic 名称、消息类型、坐标系和单位不变。
2. 在 `modules.launch.py` 中增加模块 Node 或 IncludeLaunchDescription。
3. 在主 launch 中关闭对应 Mock，例如 `use_mock_perception:=false`。
4. 运行 `scripts/check_topics.sh`。
5. 运行 `scripts/record_bag.sh <实验编号>`。
