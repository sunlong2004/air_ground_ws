import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import (
    Point,
    Pose,
    PoseStamped,
    Quaternion,
    TransformStamped,
    Twist,
    Vector3,
)
from std_msgs.msg import Header
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from ag_interfaces.msg import (
    MissionState,
    NetworkStatus,
    RelativePoseRaw,
    RelativeState,
    RendezvousReference,
    UavControlSetpoint,
    UavState,
    UgvState,
    UgvTrajectory,
)


def yaw_to_quaternion(yaw):
    half = yaw * 0.5
    return Quaternion(x=0.0, y=0.0, z=math.sin(half), w=math.cos(half))


class MockPublishers(Node):
    def __init__(self):
        super().__init__('mock_publishers')

        self.declare_parameter('publish_rate_hz', 20.0)
        self.declare_parameter('motion_radius_m', 1.0)
        self.declare_parameter('uav_height_m', 1.5)

        self.rate_hz = float(self.get_parameter('publish_rate_hz').value)
        self.radius_m = float(self.get_parameter('motion_radius_m').value)
        self.height_m = float(self.get_parameter('uav_height_m').value)
        self.angular_rate = 0.15

        self.uav_pub = self.create_publisher(UavState, '/uav/state', 10)
        self.ugv_pub = self.create_publisher(UgvState, '/ugv/state', 10)
        self.raw_pose_pub = self.create_publisher(
            RelativePoseRaw, '/perception/relative_pose_raw', 10
        )
        self.relative_state_pub = self.create_publisher(
            RelativeState, '/estimation/relative_state', 10
        )
        self.control_pub = self.create_publisher(
            UavControlSetpoint, '/uav/control_setpoint', 10
        )
        self.trajectory_pub = self.create_publisher(
            UgvTrajectory, '/ugv/trajectory', 10
        )
        self.rendezvous_pub = self.create_publisher(
            RendezvousReference, '/rendezvous/reference', 10
        )
        self.mission_pub = self.create_publisher(
            MissionState, '/mission/state', 10
        )
        self.network_pub = self.create_publisher(
            NetworkStatus, '/network/status', 10
        )

        self.tf_broadcaster = TransformBroadcaster(self)
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)
        self.start_time = self.get_clock().now()

        self.create_timer(1.0 / self.rate_hz, self.publish_fast_states)
        self.create_timer(0.1, self.publish_references)
        self.create_timer(0.5, self.publish_mission_state)
        self.create_timer(1.0, self.publish_network_status)
        self.publish_static_transforms()

        self.get_logger().info(
            f'Mock system started at {self.rate_hz:.1f} Hz'
        )

    def header(self, frame_id='world'):
        return Header(
            stamp=self.get_clock().now().to_msg(),
            frame_id=frame_id,
        )

    def elapsed_seconds(self):
        delta = self.get_clock().now() - self.start_time
        return delta.nanoseconds * 1e-9

    def current_motion(self):
        elapsed = self.elapsed_seconds()
        theta = self.angular_rate * elapsed
        ugv_x = self.radius_m * math.cos(theta)
        ugv_y = self.radius_m * math.sin(theta)
        ugv_yaw = theta + math.pi * 0.5
        ugv_vx = -self.radius_m * self.angular_rate * math.sin(theta)
        ugv_vy = self.radius_m * self.angular_rate * math.cos(theta)
        return ugv_x, ugv_y, ugv_yaw, ugv_vx, ugv_vy

    def publish_fast_states(self):
        ugv_x, ugv_y, ugv_yaw, ugv_vx, ugv_vy = self.current_motion()
        now_header = self.header()
        ugv_orientation = yaw_to_quaternion(ugv_yaw)

        uav_state = UavState()
        uav_state.header = now_header
        uav_state.flight_mode = 'MOCK_OFFBOARD'
        uav_state.position = Point(x=ugv_x, y=ugv_y, z=self.height_m)
        uav_state.orientation = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)
        uav_state.linear_velocity = Vector3(
            x=-self.radius_m * self.angular_rate * math.sin(
                self.angular_rate * self.elapsed_seconds()
            ),
            y=self.radius_m * self.angular_rate * math.cos(
                self.angular_rate * self.elapsed_seconds()
            ),
            z=0.0,
        )
        uav_state.angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        uav_state.battery_voltage = 16.0
        uav_state.armed = True
        self.uav_pub.publish(uav_state)

        ugv_state = UgvState()
        ugv_state.header = now_header
        ugv_state.drive_mode = 'MOCK_NAV2'
        ugv_state.position = Point(x=ugv_x, y=ugv_y, z=0.0)
        ugv_state.orientation = ugv_orientation
        ugv_state.linear_velocity = Vector3(x=ugv_vx, y=ugv_vy, z=0.0)
        ugv_state.angular_velocity = Vector3(
            x=0.0, y=0.0, z=self.angular_rate
        )
        ugv_state.battery_voltage = 24.0
        self.ugv_pub.publish(ugv_state)

        raw_pose = RelativePoseRaw()
        raw_pose.header = self.header('uav/camera')
        raw_pose.source_frame = 'ugv/landing_pad'
        raw_pose.target_frame = 'uav/camera'
        raw_pose.position = Point(x=0.0, y=0.0, z=self.height_m)
        raw_pose.orientation = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)
        raw_pose.covariance = self.default_covariance()
        raw_pose.confidence = 0.95
        raw_pose.detected = True
        self.raw_pose_pub.publish(raw_pose)

        relative_state = RelativeState()
        relative_state.header = self.header('world')
        relative_state.source_frame = 'ugv/landing_pad'
        relative_state.target_frame = 'uav/base_link'
        relative_state.position = Point(x=0.0, y=0.0, z=self.height_m)
        relative_state.orientation = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)
        relative_state.linear_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        relative_state.angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        relative_state.yaw = 0.0
        relative_state.covariance = self.default_covariance()
        relative_state.valid = True
        self.relative_state_pub.publish(relative_state)

        self.publish_transforms(
            now_header.stamp,
            ugv_x,
            ugv_y,
            ugv_yaw,
            ugv_orientation,
        )

    def publish_references(self):
        ugv_x, ugv_y, ugv_yaw, _, _ = self.current_motion()
        now_header = self.header()

        control = UavControlSetpoint()
        control.header = now_header
        control.position = Point(x=ugv_x, y=ugv_y, z=self.height_m)
        control.velocity = Vector3(x=0.0, y=0.0, z=0.0)
        control.yaw = 0.0
        control.yaw_rate = 0.0
        control.position_valid = True
        control.velocity_valid = True
        control.yaw_valid = True
        self.control_pub.publish(control)

        waypoint = PoseStamped()
        waypoint.header = now_header
        waypoint.pose = Pose(
            position=Point(x=ugv_x, y=ugv_y, z=0.0),
            orientation=yaw_to_quaternion(ugv_yaw),
        )
        trajectory = UgvTrajectory()
        trajectory.header = now_header
        trajectory.waypoints = [waypoint]
        trajectory.target_speed = 0.3
        self.trajectory_pub.publish(trajectory)

        rendezvous = RendezvousReference()
        rendezvous.header = now_header
        rendezvous.rendezvous_position = Point(x=ugv_x, y=ugv_y, z=0.0)
        rendezvous.rendezvous_time = 5.0
        rendezvous.uav_reference = Twist()
        rendezvous.ugv_reference = Twist()
        self.rendezvous_pub.publish(rendezvous)

    def publish_mission_state(self):
        mission = MissionState()
        mission.header = self.header()
        mission.state = MissionState.TRACK
        mission.description = 'Mock tracking and landing approach'
        self.mission_pub.publish(mission)

    def publish_network_status(self):
        network = NetworkStatus()
        network.header = self.header()
        network.link_name = 'mock/ugv_to_uav'
        network.latency_ms = 20.0
        network.packet_loss = 0.0
        network.update_rate_hz = self.rate_hz
        network.degraded = False
        self.network_pub.publish(network)

    def publish_static_transforms(self):
        camera = TransformStamped()
        camera.header.stamp = self.get_clock().now().to_msg()
        camera.header.frame_id = 'uav/base_link'
        camera.child_frame_id = 'uav/camera'
        camera.transform.translation.x = 0.10
        camera.transform.translation.y = 0.0
        camera.transform.translation.z = -0.05
        camera.transform.rotation.w = 1.0

        landing_pad = TransformStamped()
        landing_pad.header.stamp = self.get_clock().now().to_msg()
        landing_pad.header.frame_id = 'ugv/base_link'
        landing_pad.child_frame_id = 'ugv/landing_pad'
        landing_pad.transform.translation.x = 0.0
        landing_pad.transform.translation.y = 0.0
        landing_pad.transform.translation.z = 0.05
        landing_pad.transform.rotation.w = 1.0

        self.static_tf_broadcaster.sendTransform([camera, landing_pad])

    def publish_transforms(self, stamp, x, y, yaw, orientation):
        uav = TransformStamped()
        uav.header.stamp = stamp
        uav.header.frame_id = 'world'
        uav.child_frame_id = 'uav/base_link'
        uav.transform.translation.x = x
        uav.transform.translation.y = y
        uav.transform.translation.z = self.height_m
        uav.transform.rotation = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)

        ugv = TransformStamped()
        ugv.header.stamp = stamp
        ugv.header.frame_id = 'world'
        ugv.child_frame_id = 'ugv/base_link'
        ugv.transform.translation.x = x
        ugv.transform.translation.y = y
        ugv.transform.translation.z = 0.0
        ugv.transform.rotation = orientation

        self.tf_broadcaster.sendTransform([uav, ugv])

    @staticmethod
    def default_covariance():
        covariance = [0.0] * 36
        covariance[0] = 0.01
        covariance[7] = 0.01
        covariance[14] = 0.01
        covariance[21] = 0.01
        covariance[28] = 0.01
        covariance[35] = 0.01
        return covariance


def main(args=None):
    rclpy.init(args=args)
    node = MockPublishers()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
