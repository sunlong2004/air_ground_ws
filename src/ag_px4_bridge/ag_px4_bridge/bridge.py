import math

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from geometry_msgs.msg import Point, Quaternion, Vector3
from std_srvs.srv import Trigger

from ag_interfaces.msg import UavControlSetpoint, UavState
from px4_msgs.msg import (
    BatteryStatus,
    OffboardControlMode,
    TrajectorySetpoint,
    VehicleAttitude,
    VehicleCommand,
    VehicleLocalPosition,
    VehicleStatus,
)

from .transforms import (
    enu_to_px4_ned,
    enu_yaw_to_px4_heading,
    px4_heading_to_enu_yaw,
    px4_ned_to_enu,
    px4_quaternion_frd_ned_to_flu_enu,
    yaw_to_quaternion_xyzw,
)


NAV_STATE_NAMES = {
    0: 'MANUAL',
    1: 'ALTCTL',
    2: 'POSCTL',
    3: 'AUTO_MISSION',
    4: 'AUTO_LOITER',
    5: 'AUTO_RTL',
    12: 'DESCEND',
    14: 'OFFBOARD',
    17: 'AUTO_TAKEOFF',
    18: 'AUTO_LAND',
    20: 'AUTO_PRECLAND',
    21: 'ORBIT',
}


class Px4ClockMapper:
    def __init__(self):
        self._offset_ns = None

    def to_ros_stamp(self, timestamp_us, ros_now_ns):
        timestamp_ns = int(timestamp_us) * 1000
        candidate_offset = ros_now_ns - timestamp_ns
        if self._offset_ns is None or candidate_offset < self._offset_ns:
            self._offset_ns = candidate_offset
        return timestamp_ns + self._offset_ns

    def ros_now_to_px4_us(self, ros_now_ns):
        if self._offset_ns is None:
            return ros_now_ns // 1000
        return max(0, (ros_now_ns - self._offset_ns) // 1000)


class Px4Bridge(Node):
    def __init__(self):
        super().__init__('ag_px4_bridge')

        self.declare_parameter('px4_namespace', '')
        self.declare_parameter('publish_rate_hz', 20.0)
        self.declare_parameter('world_frame', 'world')
        self.declare_parameter('control_enabled', False)
        self.declare_parameter('use_px4_timestamp', True)
        self.declare_parameter('position_timeout_s', 1.0)
        self.declare_parameter('setpoint_timeout_s', 0.5)
        self.declare_parameter('auto_offboard', False)
        self.declare_parameter('auto_arm', False)
        self.declare_parameter('offboard_warmup_cycles', 10)

        self.publish_rate_hz = max(
            1.0, float(self.get_parameter('publish_rate_hz').value)
        )
        self.world_frame = str(self.get_parameter('world_frame').value)
        self.control_enabled = bool(
            self.get_parameter('control_enabled').value
        )
        self.use_px4_timestamp = bool(
            self.get_parameter('use_px4_timestamp').value
        )
        self.position_timeout_ns = int(
            float(self.get_parameter('position_timeout_s').value) * 1.0e9
        )
        self.setpoint_timeout_ns = int(
            float(self.get_parameter('setpoint_timeout_s').value) * 1.0e9
        )
        self.auto_offboard = bool(
            self.get_parameter('auto_offboard').value
        )
        self.auto_arm = bool(self.get_parameter('auto_arm').value)
        self.offboard_warmup_cycles = max(
            2, int(self.get_parameter('offboard_warmup_cycles').value)
        )

        namespace = str(self.get_parameter('px4_namespace').value).strip('/')
        self.px4_prefix = f'/{namespace}' if namespace else ''
        self.clock_mapper = Px4ClockMapper()

        self.position = None
        self.position_received_ns = None
        self.attitude = None
        self.vehicle_status = None
        self.battery_voltage = 0.0
        self.control_setpoint = None
        self.control_received_ns = None
        self.offboard_cycles = 0
        self.last_missing_position_warning_ns = 0

        self.uav_state_publisher = self.create_publisher(
            UavState, '/uav/state', 10
        )
        self.offboard_mode_publisher = self._create_px4_publisher(
            OffboardControlMode, 'offboard_control_mode'
        )
        self.trajectory_setpoint_publisher = self._create_px4_publisher(
            TrajectorySetpoint, 'trajectory_setpoint'
        )
        self.vehicle_command_publisher = self._create_px4_publisher(
            VehicleCommand, 'vehicle_command'
        )

        self.create_subscription(
            VehicleLocalPosition,
            self._px4_topic('out', 'vehicle_local_position'),
            self.on_local_position,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            VehicleAttitude,
            self._px4_topic('out', 'vehicle_attitude'),
            self.on_attitude,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            VehicleStatus,
            self._px4_topic('out', 'vehicle_status'),
            self.on_vehicle_status,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            BatteryStatus,
            self._px4_topic('out', 'battery_status'),
            self.on_battery_status,
            qos_profile_sensor_data,
        )
        self.create_subscription(
            UavControlSetpoint,
            '/uav/control_setpoint',
            self.on_control_setpoint,
            10,
        )

        self.create_service(Trigger, '~/arm', self.on_arm)
        self.create_service(Trigger, '~/disarm', self.on_disarm)
        self.create_service(Trigger, '~/set_offboard', self.on_set_offboard)
        self.create_service(Trigger, '~/land', self.on_land)

        self.create_timer(1.0 / self.publish_rate_hz, self.publish_uav_state)
        self.create_timer(1.0 / self.publish_rate_hz, self.publish_control)

        self.get_logger().info(
            'PX4 bridge started: '
            f'px4_prefix={self.px4_prefix or "/"}, '
            f'control_enabled={self.control_enabled}'
        )

    def _px4_topic(self, direction, name):
        return f'{self.px4_prefix}/fmu/{direction}/{name}'

    def _create_px4_publisher(self, message_type, topic_name):
        return self.create_publisher(
            message_type,
            self._px4_topic('in', topic_name),
            qos_profile_sensor_data,
        )

    def _now_ns(self):
        return self.get_clock().now().nanoseconds

    def _stamp_for_px4(self, timestamp_us):
        now = self.get_clock().now()
        if not self.use_px4_timestamp:
            return now.to_msg()

        stamp_ns = self.clock_mapper.to_ros_stamp(
            timestamp_us, now.nanoseconds
        )
        stamp = now.to_msg()
        stamp.sec = stamp_ns // 1_000_000_000
        stamp.nanosec = stamp_ns % 1_000_000_000
        return stamp

    def on_local_position(self, message):
        self.position = message
        self.position_received_ns = self._now_ns()

    def on_attitude(self, message):
        self.attitude = message

    def on_vehicle_status(self, message):
        self.vehicle_status = message

    def on_battery_status(self, message):
        values = getattr(message, 'voltage_v', 0.0)
        try:
            voltages = list(values)
        except TypeError:
            self.battery_voltage = float(values)
            return

        if not voltages:
            self.battery_voltage = 0.0
            return

        connected = list(getattr(message, 'connected', []))
        for index, voltage in enumerate(voltages):
            if index >= len(connected) or connected[index]:
                self.battery_voltage = float(voltage)
                return
        self.battery_voltage = float(voltages[0])

    def on_control_setpoint(self, message):
        self.control_setpoint = message
        self.control_received_ns = self._now_ns()

    def _position_is_fresh(self):
        if self.position is None or self.position_received_ns is None:
            return False
        return self._now_ns() - self.position_received_ns <= self.position_timeout_ns

    def _control_is_fresh(self):
        if self.control_setpoint is None or self.control_received_ns is None:
            return False
        if not (
            self.control_setpoint.position_valid
            or self.control_setpoint.velocity_valid
        ):
            return False
        return self._now_ns() - self.control_received_ns <= self.setpoint_timeout_ns

    def publish_uav_state(self):
        if not self._position_is_fresh():
            now_ns = self._now_ns()
            if now_ns - self.last_missing_position_warning_ns > 5_000_000_000:
                self.get_logger().warning(
                    'No fresh PX4 vehicle_local_position; /uav/state is paused'
                )
                self.last_missing_position_warning_ns = now_ns
            return

        position = self.position
        message = UavState()
        message.header.stamp = self._stamp_for_px4(position.timestamp)
        message.header.frame_id = self.world_frame

        enu_position = px4_ned_to_enu((position.x, position.y, position.z))
        enu_velocity = px4_ned_to_enu((position.vx, position.vy, position.vz))
        message.position = Point(
            x=enu_position[0],
            y=enu_position[1],
            z=enu_position[2],
        )
        message.linear_velocity = Vector3(
            x=enu_velocity[0],
            y=enu_velocity[1],
            z=enu_velocity[2],
        )

        if self.attitude is not None:
            x, y, z, w = px4_quaternion_frd_ned_to_flu_enu(
                self.attitude.q
            )
            message.orientation = Quaternion(x=x, y=y, z=z, w=w)
        else:
            enu_yaw = px4_heading_to_enu_yaw(position.heading)
            x, y, z, w = yaw_to_quaternion_xyzw(enu_yaw)
            message.orientation = Quaternion(x=x, y=y, z=z, w=w)

        message.angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        message.battery_voltage = float(self.battery_voltage)

        if self.vehicle_status is not None:
            nav_state = int(getattr(self.vehicle_status, 'nav_state', -1))
            message.flight_mode = NAV_STATE_NAMES.get(
                nav_state, f'PX4_NAV_{nav_state}'
            )
            message.armed = (
                int(getattr(self.vehicle_status, 'arming_state', 0))
                == int(getattr(VehicleStatus, 'ARMING_STATE_ARMED', 2))
            )
        else:
            message.flight_mode = 'PX4_UNKNOWN'
            message.armed = False

        self.uav_state_publisher.publish(message)

    def publish_control(self):
        if (
            not self.control_enabled
            or not self._control_is_fresh()
            or not self._position_is_fresh()
        ):
            return

        if self.auto_offboard and self.offboard_cycles >= self.offboard_warmup_cycles:
            if self.offboard_cycles == self.offboard_warmup_cycles:
                self.send_vehicle_command(176, 1.0, 6.0)
                if self.auto_arm:
                    self.send_vehicle_command(400, 1.0, 0.0)

        self.publish_offboard_mode()
        self.publish_trajectory_setpoint()
        self.offboard_cycles += 1

    def publish_offboard_mode(self):
        message = OffboardControlMode()
        message.timestamp = self.clock_mapper.ros_now_to_px4_us(self._now_ns())
        message.position = bool(self.control_setpoint.position_valid)
        message.velocity = bool(
            self.control_setpoint.velocity_valid
            and not self.control_setpoint.position_valid
        )
        message.acceleration = False
        message.attitude = False
        message.body_rate = False
        message.thrust_and_torque = False
        message.direct_actuator = False
        self.offboard_mode_publisher.publish(message)

    def publish_trajectory_setpoint(self):
        setpoint = self.control_setpoint
        message = TrajectorySetpoint()
        message.timestamp = self.clock_mapper.ros_now_to_px4_us(self._now_ns())

        if setpoint.position_valid:
            position = enu_to_px4_ned(
                (setpoint.position.x, setpoint.position.y, setpoint.position.z)
            )
        else:
            position = (math.nan, math.nan, math.nan)

        if setpoint.velocity_valid:
            velocity = enu_to_px4_ned(
                (setpoint.velocity.x, setpoint.velocity.y, setpoint.velocity.z)
            )
        else:
            velocity = (math.nan, math.nan, math.nan)

        self._set_xyz(message, 'position', ('x', 'y', 'z'), position)
        self._set_xyz(message, 'velocity', ('vx', 'vy', 'vz'), velocity)
        self._set_xyz(message, 'acceleration', ('ax', 'ay', 'az'), (
            math.nan,
            math.nan,
            math.nan,
        ))

        message.yaw = (
            enu_yaw_to_px4_heading(setpoint.yaw)
            if setpoint.yaw_valid
            else math.nan
        )
        message.yawspeed = (
            -float(setpoint.yaw_rate) if setpoint.yaw_valid else math.nan
        )
        self.trajectory_setpoint_publisher.publish(message)

    @staticmethod
    def _set_xyz(message, vector_field, legacy_fields, values):
        if hasattr(message, vector_field):
            setattr(message, vector_field, [float(value) for value in values])
            return
        for field, value in zip(legacy_fields, values):
            setattr(message, field, float(value))

    def send_vehicle_command(self, command, param1=0.0, param2=0.0):
        message = VehicleCommand()
        message.timestamp = self.clock_mapper.ros_now_to_px4_us(self._now_ns())
        message.command = int(command)
        message.param1 = float(param1)
        message.param2 = float(param2)
        message.target_system = 1
        message.target_component = 1
        message.source_system = 1
        message.source_component = 1
        message.from_external = True
        self.vehicle_command_publisher.publish(message)
        return True

    def on_arm(self, _request, response):
        if not self._position_is_fresh():
            response.success = False
            response.message = 'No fresh PX4 position; arm command not sent'
            return response
        self.send_vehicle_command(400, 1.0, 0.0)
        response.success = True
        response.message = 'Arm command published; verify PX4 armed state'
        return response

    def on_disarm(self, _request, response):
        self.send_vehicle_command(400, 0.0, 0.0)
        response.success = True
        response.message = 'Disarm command published; verify PX4 armed state'
        return response

    def on_set_offboard(self, _request, response):
        if not self.control_enabled:
            response.success = False
            response.message = 'control_enabled is false'
            return response
        if not self._position_is_fresh():
            response.success = False
            response.message = 'No fresh PX4 position; Offboard request not sent'
            return response
        if not self._control_is_fresh():
            response.success = False
            response.message = 'No fresh /uav/control_setpoint'
            return response
        self.send_vehicle_command(176, 1.0, 6.0)
        response.success = True
        response.message = 'Offboard mode request published'
        return response

    def on_land(self, _request, response):
        self.send_vehicle_command(21)
        response.success = True
        response.message = 'Land command published'
        return response


def main(args=None):
    rclpy.init(args=args)
    node = Px4Bridge()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
