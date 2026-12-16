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

## PX4 坐标转换

PX4 原生使用局部 `NED` 世界坐标和 `FRD` 机体系，系统统一接口只使用
ROS REP-103 的 `ENU` 世界坐标和 `FLU` 机体系。

- 位置和线速度：`(east, north, up) = (north, east, -down)`。
- 姿态：由 `FRD/NED` 四元数转换到 `FLU/ENU`。
- 航向：PX4 `heading=0` 指向北，转换后的 ROS yaw 为 `+pi/2`。
- PX4 适配由 `ag_px4_bridge` 完成，A1/A2/A3/B2/B3 不得自行混用 NED。
- PX4 消息时间戳必须经过桥接节点的时钟映射后才写入统一消息。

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

## PX4 控制服务

`ag_px4_bridge` 默认只发布遥测。只有在 `control_enabled=true` 并收到新鲜的
`/uav/control_setpoint` 后，桥接节点才会向 PX4 发送 Offboard 心跳。

| Service | 类型 | 作用 |
|---|---|---|
| `/ag_px4_bridge/set_offboard` | `std_srvs/srv/Trigger` | 请求进入 Offboard |
| `/ag_px4_bridge/arm` | `std_srvs/srv/Trigger` | 请求解锁 |
| `/ag_px4_bridge/disarm` | `std_srvs/srv/Trigger` | 请求上锁 |
| `/ag_px4_bridge/land` | `std_srvs/srv/Trigger` | 请求降落 |

服务返回 `success=true` 只表示命令已发布，最终结果必须以
`/uav/state` 和 PX4 `vehicle_command_ack` 为准。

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
