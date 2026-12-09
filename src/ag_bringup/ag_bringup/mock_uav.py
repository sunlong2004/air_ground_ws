from geometry_msgs.msg import Point, Vector3
from tf2_ros import TransformBroadcaster

from ag_interfaces.msg import UavState

from .mock_common import (
    IDENTITY,
    MotionMockNode,
    make_transform,
    run_node,
)


class MockUav(MotionMockNode):
    def __init__(self):
        super().__init__('mock_uav')
        self.publisher = self.create_publisher(UavState, '/uav/state', 10)
        self.tf_broadcaster = TransformBroadcaster(self)
        self.create_timer(1.0 / self.rate_hz, self.publish_state)

    def publish_state(self):
        x, y, _, vx, vy = self.motion()
        header = self.header()

        state = UavState()
        state.header = header
        state.flight_mode = 'MOCK_OFFBOARD'
        state.position = Point(x=x, y=y, z=self.height_m)
        state.orientation = IDENTITY
        state.linear_velocity = Vector3(x=vx, y=vy, z=0.0)
        state.angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        state.battery_voltage = 16.0
        state.armed = True
        self.publisher.publish(state)

        self.tf_broadcaster.sendTransform(
            make_transform(
                'world',
                'uav/base_link',
                header.stamp,
                x,
                y,
                self.height_m,
                IDENTITY,
            )
        )


def main(args=None):
    run_node(MockUav, args)


if __name__ == '__main__':
    main()
