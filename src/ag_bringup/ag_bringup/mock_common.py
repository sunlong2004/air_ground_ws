import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Quaternion, TransformStamped
from std_msgs.msg import Header


IDENTITY = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)


def yaw_to_quaternion(yaw):
    half = yaw * 0.5
    return Quaternion(x=0.0, y=0.0, z=math.sin(half), w=math.cos(half))


def default_covariance():
    covariance = [0.0] * 36
    covariance[0] = 0.01
    covariance[7] = 0.01
    covariance[14] = 0.01
    covariance[21] = 0.01
    covariance[28] = 0.01
    covariance[35] = 0.01
    return covariance


def make_transform(parent, child, stamp, x, y, z, rotation=None):
    transform = TransformStamped()
    transform.header.stamp = stamp
    transform.header.frame_id = parent
    transform.child_frame_id = child
    transform.transform.translation.x = float(x)
    transform.transform.translation.y = float(y)
    transform.transform.translation.z = float(z)
    transform.transform.rotation = rotation if rotation is not None else IDENTITY
    return transform


class MotionMockNode(Node):
    def __init__(self, node_name, default_rate_hz=20.0):
        super().__init__(node_name)
        self.declare_parameter('publish_rate_hz', default_rate_hz)
        self.declare_parameter('motion_radius_m', 1.0)
        self.declare_parameter('angular_rate_rad_s', 0.15)
        self.declare_parameter('uav_height_m', 1.5)

        self.rate_hz = float(self.get_parameter('publish_rate_hz').value)
        self.radius_m = float(self.get_parameter('motion_radius_m').value)
        self.angular_rate = float(
            self.get_parameter('angular_rate_rad_s').value
        )
        self.height_m = float(self.get_parameter('uav_height_m').value)
        self.start_time = self.get_clock().now()

    def header(self, frame_id='world'):
        return Header(
            stamp=self.get_clock().now().to_msg(),
            frame_id=frame_id,
        )

    def motion(self):
        elapsed = (self.get_clock().now() - self.start_time).nanoseconds * 1e-9
        theta = self.angular_rate * elapsed
        x = self.radius_m * math.cos(theta)
        y = self.radius_m * math.sin(theta)
        yaw = theta + math.pi * 0.5
        vx = -self.radius_m * self.angular_rate * math.sin(theta)
        vy = self.radius_m * self.angular_rate * math.cos(theta)
        return x, y, yaw, vx, vy


def run_node(node_type, args=None):
    rclpy.init(args=args)
    node = node_type()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()
