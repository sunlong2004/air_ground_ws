from geometry_msgs.msg import Point, Vector3

from ag_interfaces.msg import RelativeState

from .mock_common import (
    IDENTITY,
    MotionMockNode,
    default_covariance,
    run_node,
)


class MockEstimator(MotionMockNode):
    def __init__(self):
        super().__init__('mock_estimator')
        self.publisher = self.create_publisher(
            RelativeState, '/estimation/relative_state', 10
        )
        self.create_timer(1.0 / self.rate_hz, self.publish_state)

    def publish_state(self):
        message = RelativeState()
        message.header = self.header('world')
        message.source_frame = 'ugv/landing_pad'
        message.target_frame = 'uav/base_link'
        message.position = Point(x=0.0, y=0.0, z=self.height_m)
        message.orientation = IDENTITY
        message.linear_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        message.angular_velocity = Vector3(x=0.0, y=0.0, z=0.0)
        message.yaw = 0.0
        message.covariance = default_covariance()
        message.valid = True
        self.publisher.publish(message)


def main(args=None):
    run_node(MockEstimator, args)


if __name__ == '__main__':
    main()
