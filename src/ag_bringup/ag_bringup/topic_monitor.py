import time

import rclpy
from rclpy.node import Node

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


class TopicMonitor(Node):
    def __init__(self):
        super().__init__('topic_monitor')
        self.declare_parameter('report_period_sec', 5.0)
        self.report_period = float(
            self.get_parameter('report_period_sec').value
        )

        self.counts = {
            '/uav/state': 0,
            '/ugv/state': 0,
            '/perception/relative_pose_raw': 0,
            '/estimation/relative_state': 0,
            '/uav/control_setpoint': 0,
            '/ugv/trajectory': 0,
            '/rendezvous/reference': 0,
            '/mission/state': 0,
            '/network/status': 0,
        }
        message_types = [
            (UavState, '/uav/state'),
            (UgvState, '/ugv/state'),
            (RelativePoseRaw, '/perception/relative_pose_raw'),
            (RelativeState, '/estimation/relative_state'),
            (UavControlSetpoint, '/uav/control_setpoint'),
            (UgvTrajectory, '/ugv/trajectory'),
            (RendezvousReference, '/rendezvous/reference'),
            (MissionState, '/mission/state'),
            (NetworkStatus, '/network/status'),
        ]

        self._topic_subscriptions = []
        for message_type, topic in message_types:
            callback = self.make_callback(topic)
            self._topic_subscriptions.append(
                self.create_subscription(message_type, topic, callback, 10)
            )

        self.last_report = time.monotonic()
        self.create_timer(self.report_period, self.report)
        self.get_logger().info('Topic monitor started')

    def make_callback(self, topic):
        def callback(_message):
            self.counts[topic] += 1

        return callback

    def report(self):
        now = time.monotonic()
        elapsed = now - self.last_report
        self.last_report = now
        self.get_logger().info('--- topic rates ---')
        for topic, count in self.counts.items():
            rate = count / elapsed if elapsed > 0.0 else 0.0
            if rate > 0.0:
                self.get_logger().info(f'{topic}: {rate:.1f} Hz')
            else:
                self.get_logger().warning(f'{topic}: 0.0 Hz')
            self.counts[topic] = 0


def main(args=None):
    rclpy.init(args=args)
    node = TopicMonitor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
