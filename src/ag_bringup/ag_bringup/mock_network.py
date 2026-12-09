from ag_interfaces.msg import NetworkStatus

from .mock_common import MotionMockNode, run_node


class MockNetwork(MotionMockNode):
    def __init__(self):
        super().__init__('mock_network', default_rate_hz=1.0)
        self.publisher = self.create_publisher(
            NetworkStatus, '/network/status', 10
        )
        self.create_timer(1.0 / self.rate_hz, self.publish_status)

    def publish_status(self):
        message = NetworkStatus()
        message.header = self.header()
        message.link_name = 'mock/ugv_to_uav'
        message.latency_ms = 20.0
        message.packet_loss = 0.0
        message.update_rate_hz = 20.0
        message.degraded = False
        self.publisher.publish(message)


def main(args=None):
    run_node(MockNetwork, args)


if __name__ == '__main__':
    main()
