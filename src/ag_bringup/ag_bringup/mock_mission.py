from ag_interfaces.msg import MissionState

from .mock_common import MotionMockNode, run_node


class MockMission(MotionMockNode):
    def __init__(self):
        super().__init__('mock_mission', default_rate_hz=2.0)
        self.publisher = self.create_publisher(
            MissionState, '/mission/state', 10
        )
        self.create_timer(1.0 / self.rate_hz, self.publish_state)

    def publish_state(self):
        message = MissionState()
        message.header = self.header()
        message.state = MissionState.TRACK
        message.description = 'Mock tracking and landing approach'
        self.publisher.publish(message)


def main(args=None):
    run_node(MockMission, args)


if __name__ == '__main__':
    main()
