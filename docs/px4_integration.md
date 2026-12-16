# PX4 SITL 与 ROS 2 接入

## 1. 当前源码事实

当前共享目录中的 PX4 源码已经包含 `msg/versioned`，其消息代际晚于 PX4
v1.14。仅依据根目录 `package.xml` 的 `1.14.0` 判断版本会得到错误结论。

因此本项目不直接使用 PX4 1.14 的 `px4_msgs` 分支，而是：

1. 从 `third_party/PX4-Autopilot.commit` 锁定 PX4 源码版本。
2. 从锁定版本的官方 `PX4/px4_msgs` 安装 ROS 2 包骨架。
3. 用当前 `$HOME/PX4-Autopilot/msg` 覆盖该包的消息定义。
4. 保证 ROS 2 消息与 PX4 uXRCE-DDS client 完全一致。

## 2. 目录

```text
~/PX4-Autopilot/                       # PX4 SITL
~/air_ground_ws/
  src/
    third_party/px4_msgs/              # 第三方消息包
    ag_px4_bridge/                     # C3 自研适配层
```

## 3. 安装顺序

### 3.1 PX4 编译依赖

```bash
cd ~/air_ground_ws
./scripts/setup_px4_sitl.sh
```

脚本调用 PX4 官方 `Tools/setup/ubuntu.sh`。首次安装依赖较多，耗时较长。

### 3.2 Micro XRCE-DDS Agent

```bash
cd ~/air_ground_ws
./scripts/setup_micro_xrce_agent.sh
MicroXRCEAgent --help
```

Humble 对应 Agent 版本固定为 `v2.4.2`。
脚本在独立工作区 `~/micro_xrce_ws` 中构建 Agent，避免与主平台工作区耦合。

### 3.3 px4_msgs 与桥接包

```bash
cd ~/air_ground_ws
./scripts/setup_px4_ros2.sh
```

该脚本会同步消息定义并编译：

- `px4_msgs`
- `ag_interfaces`
- `ag_bringup`
- `ag_px4_bridge`

### 3.4 编译 PX4 SITL

```bash
cd ~/air_ground_ws
./scripts/build_px4_sitl.sh
```

## 4. 启动

终端 A：

```bash
cd ~/air_ground_ws
./scripts/run_px4_sitl.sh
```

该脚本先启动 `MicroXRCEAgent udp4 -p 8888`，再运行 PX4 Gazebo Classic SITL。

终端 B：

```bash
cd ~/air_ground_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
ros2 launch ag_bringup px4_bringup.launch.py
```

终端 C：

```bash
cd ~/air_ground_ws
source /opt/ros/humble/setup.bash
source install/setup.bash
./scripts/check_px4_link.sh
```

## 5. 控制测试

默认 `control_enabled=false`。确认遥测和坐标转换正确后，才允许打开控制：

```bash
ros2 launch ag_bringup px4_bringup.launch.py \
  control_enabled:=true use_mock_control:=false
```

首次只允许使用固定悬停设定点。另开终端发布 `/uav/control_setpoint`：

```bash
ros2 topic pub -r 20 /uav/control_setpoint \
  ag_interfaces/msg/UavControlSetpoint \
  "{header: {frame_id: world}, position: {x: 0.0, y: 0.0, z: 1.5}, velocity: {x: 0.0, y: 0.0, z: 0.0}, yaw: 0.0, yaw_rate: 0.0, position_valid: true, velocity_valid: true, yaw_valid: true}"
```

随后依次调用：

```bash
ros2 service call /ag_px4_bridge/set_offboard std_srvs/srv/Trigger "{}"
ros2 service call /ag_px4_bridge/arm std_srvs/srv/Trigger "{}"
```

停止设定点发布后，桥接节点应停止发送 Offboard 心跳。检查：

```bash
timeout 3 ros2 topic hz /fmu/in/offboard_control_mode || true
ros2 topic echo /fmu/out/vehicle_status --once --qos-reliability best_effort
```

不要在真实飞行器上通过此阶段脚本直接解锁。真实飞行必须经过安全绳、低高度、
人工接管和项目组安全流程。

## 6. 验收

- `/fmu/out/vehicle_local_position` 有数据。
- `/fmu/out/vehicle_status` 有数据。
- `/uav/state` 类型为 `ag_interfaces/msg/UavState`。
- `/uav/state` 频率不低于 20 Hz。
- UAV 向北运动时，系统 `+Y` 增大；向东运动时，系统 `+X` 增大；上升时 `+Z` 增大。
- `/uav/state` 只有一个发布者，PX4 接入时 `use_mock_uav` 必须为 `false`。
- 控制超时后，`/fmu/in/offboard_control_mode` 停止发布，PX4 按已配置的 failsafe 退出 Offboard。
- 本阶段保存版本记录、检查输出和包含 PX4 原始 topic 与 `/uav/state` 的 rosbag。
