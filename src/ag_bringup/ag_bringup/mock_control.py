from geometry_msgs.msg import Point, Vector3

from ag_interfaces.msg import UavControlSetpoint

from .mock_common import MotionMockNode, run_node


class MockControl(MotionMockNode):
    def __init__(self):
        super().__init__('mock_control')
        self.publisher = self.create_publisher(
            UavControlSetpoint, '/uav/control_setpoint', 10
        )
        self.create_timer(1.0 / self.rate_hz, self.publish_setpoint)

    def publish_setpoint(self):
        x, y, _, _, _ = self.motion()
        message = UavControlSetpoint()
        message.header = self.header()
        message.position = Point(x=x, y=y, z=self.height_m)
        message.velocity = Vector3(x=0.0, y=0.0, z=0.0)
        message.yaw = 0.0
        message.yaw_rate = 0.0
        message.position_valid = True
        message.velocity_valid = True
        message.yaw_valid = True
        self.publisher.publish(message)


def main(args=None):
    run_node(MockControl, args)


if __name__ == '__main__':
    main()
