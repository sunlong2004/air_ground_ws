from geometry_msgs.msg import Point, Pose, PoseStamped, Vector3
from tf2_ros import StaticTransformBroadcaster, TransformBroadcaster

from ag_interfaces.msg import UgvState, UgvTrajectory

from .mock_common import (
    IDENTITY,
    MotionMockNode,
    make_transform,
    run_node,
    yaw_to_quaternion,
)


class MockUgv(MotionMockNode):
    def __init__(self):
        super().__init__('mock_ugv')
        self.state_publisher = self.create_publisher(
            UgvState, '/ugv/state', 10
        )
        self.trajectory_publisher = self.create_publisher(
            UgvTrajectory, '/ugv/trajectory', 10
        )
        self.tf_broadcaster = TransformBroadcaster(self)
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)

        self.create_timer(1.0 / self.rate_hz, self.publish_state)
        self.create_timer(0.1, self.publish_trajectory)
        self.publish_static_transform()

    def publish_state(self):
        x, y, yaw, vx, vy = self.motion()
        header = self.header()
        orientation = yaw_to_quaternion(yaw)

        state = UgvState()
        state.header = header
        state.drive_mode = 'MOCK_NAV2'
        state.position = Point(x=x, y=y, z=0.0)
        state.orientation = orientation
        state.linear_velocity = Vector3(x=vx, y=vy, z=0.0)
        state.angular_velocity = Vector3(
            x=0.0, y=0.0, z=self.angular_rate
        )
        state.battery_voltage = 24.0
        self.state_publisher.publish(state)

        self.tf_broadcaster.sendTransform(
            make_transform(
                'world',
                'ugv/base_link',
                header.stamp,
                x,
                y,
                0.0,
                orientation,
            )
        )

    def publish_trajectory(self):
        x, y, yaw, _, _ = self.motion()
        header = self.header()
        waypoint = PoseStamped()
        waypoint.header = header
        waypoint.pose = Pose(
            position=Point(x=x, y=y, z=0.0),
            orientation=yaw_to_quaternion(yaw),
        )

        trajectory = UgvTrajectory()
        trajectory.header = header
        trajectory.waypoints = [waypoint]
        trajectory.target_speed = 0.3
        self.trajectory_publisher.publish(trajectory)

    def publish_static_transform(self):
        stamp = self.get_clock().now().to_msg()
        self.static_tf_broadcaster.sendTransform(
            make_transform(
                'ugv/base_link',
                'ugv/landing_pad',
                stamp,
                0.0,
                0.0,
                0.05,
                IDENTITY,
            )
        )


def main(args=None):
    run_node(MockUgv, args)


if __name__ == '__main__':
    main()
