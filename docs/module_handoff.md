# 模块接入与交接说明

真实模块作为独立 ROS 2 包加入 `air_ground_ws/src`，不得直接修改其他模块代码。

## 模块最小交付

每个模块提交时必须包含：

- ROS 2 包和 `package.xml`
- 启动文件
- 参数文件
- 输入/输出 topic 说明
- 消息类型、坐标系、单位、频率
- 运行命令
- 一段可复现的 rosbag 或测试数据

## 接入步骤

1. 把模块包放入 `src/`。
2. 在 `modules.launch.py` 中增加模块启动项。
3. 在主 launch 中关闭对应的 `use_mock_*` 参数。
4. 编译并 source 工作区。
5. 运行 `scripts/check_topics.sh`。
6. 运行 `scripts/record_bag.sh <实验编号>`。

## 模块槽位

| 槽位 | Mock 参数 | 真实输出 |
|---|---|---|
| UAV 状态 | `use_mock_uav` | `/uav/state` |
| UGV 状态/轨迹 | `use_mock_ugv` | `/ugv/state`、`/ugv/trajectory` |
| A1 相对感知 | `use_mock_perception` | `/perception/relative_pose_raw` |
| A2 相对估计 | `use_mock_estimation` | `/estimation/relative_state` |
| A3 UAV 控制 | `use_mock_control` | `/uav/control_setpoint` |
| B2 会合规划 | `use_mock_rendezvous` | `/rendezvous/reference` |
| B3 任务决策 | `use_mock_mission` | `/mission/state` |
| C2 通信状态 | `use_mock_network` | `/network/status` |

## 禁止事项

- 不修改统一消息字段来适配单个模块。
- 不发布两个同名控制 topic。
- 不使用未声明的 frame。
- 不把测试数据路径写死到代码中。
