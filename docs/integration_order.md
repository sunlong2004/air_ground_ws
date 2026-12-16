# 空地协同系统复用与自研顺序

本文冻结 `air_ground_ws` 在 C3 系统集成阶段的技术边界。原则是：
成熟能力直接复用，系统只自研接口适配、运行编排、实验与验收能力。

## 1. 复用与自研边界

| 类别 | 内容 | 来源 | C3 的职责 |
|---|---|---|---|
| 飞控与 SITL | PX4-Autopilot、Gazebo Classic SITL | 第三方源码 | 固定版本、启动、监控，不修改飞控核心 |
| PX4 消息 | `px4_msgs` | 与 PX4 源码同步 | 固定版本、编译、检查兼容性 |
| 仿真器 | Gazebo Classic 11 | 系统依赖 | 场景、初始条件、评测入口 |
| UGV 导航 | Nav2 | 第三方基线 | 接入 `/ugv/state`、`/ugv/trajectory` |
| 状态融合 | robot_localization | 第三方基线 | 接入 `/estimation/relative_state` 并评测 |
| 视觉检测 | apriltag_ros | 第三方基线 | 接入 `/perception/relative_pose_raw` |
| 任务决策 | BehaviorTree.CPP / ROS 2 | 第三方基线 | 接入 `/mission/state` 与安全回退 |
| 建图 | RTAB-Map / FAST-LIO | 第三方基线 | 接入 `/map`、运行和指标记录 |
| 统一消息 | `ag_interfaces` | 自研 | 锁定字段、坐标系、单位和 QoS |
| PX4 适配 | `ag_px4_bridge` | 自研 | NED/FRD 与 ENU/FLU 转换、Offboard 接口 |
| 系统启动 | `ag_bringup` | 自研 | Mock/仿真/真机组合，模块热插槽 |
| 实验平台 | `ag_experiment` | 自研 | 实验元数据、rosbag、指标和回归 |
| 健康监督 | `ag_system_monitor` | 自研 | 话题频率、超时、状态冲突和故障注入 |

## 2. 实施顺序

### 阶段 P0：平台底座

1. 固定 ROS 2 Humble、Gazebo Classic 11、PX4 源码和 `px4_msgs` 版本。
2. 编译 `ag_interfaces`、`ag_bringup`、`ag_sim_world`。
3. 用纯 Mock 验证 9 个核心 topic、TF 和 rosbag。

验收：一条 launch 启动 Mock 全链，topic 频率和消息类型符合接口合同。

### 阶段 P1：真实 UAV 数据源

1. 启动 Micro XRCE-DDS Agent 和 PX4 SITL。
2. `ag_px4_bridge` 订阅 PX4 本地位置、姿态、状态和电池。
3. 将 PX4 NED/FRD 数据转换为系统统一的 ENU/FLU `/uav/state`。
4. 保持 UAV Mock 关闭，确认 `/uav/state` 只有一个发布者。

验收：PX4 中 UAV 移动时 `/uav/state` 跟随变化，频率不低于 20 Hz。

### 阶段 P2：真实 UAV 控制接口

1. 将 `/uav/control_setpoint` 转换为 PX4 Offboard 心跳和轨迹设定点。
2. 显式开启 `control_enabled`，先测试悬停，再测试起降和轨迹。
3. 增加超时停发、模式确认、人工接管和 failsafe 记录。

验收：Offboard 可重复进入和退出；超时后 PX4 能退出 Offboard；无重复控制发布者。

### 阶段 P3：UGV 与基础状态源

按文档建议先替换数据源：

1. B1 的 `/ugv/state`、`/ugv/trajectory`。
2. A1 的 `/perception/relative_pose_raw`。
3. C2 的 `/network/status`。

每替换一个模块，都要关闭对应 Mock 并运行同一套回归场景。

### 阶段 P4：依赖型算法

1. A2 的 `/estimation/relative_state`。
2. B2 的 `/rendezvous/reference`。
3. A3 的真实 UAV 控制策略。
4. B3 的 `/mission/state`。

### 阶段 P5：任务与系统验证

1. C1 地图和巡检结果接入。
2. 完成运输、起飞、巡检、会合、移动降落闭环。
3. 执行静止、匀速、变速、转弯、遮挡、延迟、丢包和组合故障场景。
4. 自动生成成功率、落点误差、轨迹误差、延迟和任务时间数据。

## 3. 替换规则

- 第三方源码放在 `third_party`，不复制进自研包。
- 真实模块不能修改统一消息字段；适配工作放在模块自己的适配层。
- 同一核心 topic 必须只有一个发布者。
- 每次替换只能关闭一个 Mock，并立即跑接口回归。
- 默认安全状态是“只读遥测、不自动解锁、不自动进入 Offboard”。
- 每次实验必须保存 Git commit、参数快照、rosbag、场景编号和结果摘要。
