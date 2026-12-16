from geometry_msgs.msg import Point, Twist

from ag_interfaces.msg import RendezvousReference

from .mock_common import MotionMockNode, run_node


class MockRendezvous(MotionMockNode):
    def __init__(self):
        super().__init__('mock_rendezvous', default_rate_hz=10.0)
        self.publisher = self.create_publisher(
            RendezvousReference, '/rendezvous/reference', 10
        )
        self.create_timer(1.0 / self.rate_hz, self.publish_reference)

    def publish_reference(self):
        x, y, _, _, _ = self.motion()
        message = RendezvousReference()
        message.header = self.header()
        message.rendezvous_position = Point(x=x, y=y, z=0.0)
        message.rendezvous_time = 5.0
        message.uav_reference = Twist()
        message.ugv_reference = Twist()
        self.publisher.publish(message)


def main(args=None):
    run_node(MockRendezvous, args)


if __name__ == '__main__':
    main()
