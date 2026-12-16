from geometry_msgs.msg import Point
from tf2_ros import StaticTransformBroadcaster

from ag_interfaces.msg import RelativePoseRaw

from .mock_common import (
    IDENTITY,
    MotionMockNode,
    default_covariance,
    make_transform,
    run_node,
)


class MockPerception(MotionMockNode):
    def __init__(self):
        super().__init__('mock_perception')
        self.publisher = self.create_publisher(
            RelativePoseRaw, '/perception/relative_pose_raw', 10
        )
        self.static_tf_broadcaster = StaticTransformBroadcaster(self)
        self.create_timer(1.0 / self.rate_hz, self.publish_pose)
        self.publish_static_transform()

    def publish_pose(self):
        message = RelativePoseRaw()
        message.header = self.header('uav/camera')
        message.source_frame = 'ugv/landing_pad'
        message.target_frame = 'uav/camera'
        message.position = Point(x=0.0, y=0.0, z=self.height_m)
        message.orientation = IDENTITY
        message.covariance = default_covariance()
        message.confidence = 0.95
        message.detected = True
        self.publisher.publish(message)

    def publish_static_transform(self):
        stamp = self.get_clock().now().to_msg()
        self.static_tf_broadcaster.sendTransform(
            make_transform(
                'uav/base_link',
                'uav/camera',
                stamp,
                0.10,
                0.0,
                -0.05,
                IDENTITY,
            )
        )


def main(args=None):
    run_node(MockPerception, args)


if __name__ == '__main__':
    main()
