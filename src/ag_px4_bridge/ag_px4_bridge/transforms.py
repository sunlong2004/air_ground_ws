import math


SQRT_HALF = math.sqrt(0.5)


def wrap_pi(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


def px4_ned_to_enu(values):
    north, east, down = values
    return east, north, -down


def enu_to_px4_ned(values):
    east, north, up = values
    return north, east, -up


def px4_heading_to_enu_yaw(heading):
    return wrap_pi(0.5 * math.pi - heading)


def enu_yaw_to_px4_heading(yaw):
    return wrap_pi(0.5 * math.pi - yaw)


def px4_quaternion_frd_ned_to_flu_enu(q_wxyz):
    """Convert PX4 FRD/NED attitude to ROS FLU/ENU attitude."""
    qw, qx, qy, qz = (float(value) for value in q_wxyz)
    norm = math.sqrt(qw * qw + qx * qx + qy * qy + qz * qz)
    if norm <= 1.0e-12:
        return 0.0, 0.0, 0.0, 1.0

    qw /= norm
    qx /= norm
    qy /= norm
    qz /= norm

    # R_ENU_FLU = C_ENU_NED * R_NED_FRD * C_FLU_FRD
    ros_w = -SQRT_HALF * (qw + qz)
    ros_x = -SQRT_HALF * (qx + qy)
    ros_y = SQRT_HALF * (qy - qx)
    ros_z = SQRT_HALF * (qz - qw)
    return ros_x, ros_y, ros_z, ros_w


def yaw_to_quaternion_xyzw(yaw):
    half = 0.5 * yaw
    return 0.0, 0.0, math.sin(half), math.cos(half)


def quaternion_to_yaw_xyzw(quaternion):
    x, y, z, w = quaternion
    sin_yaw = 2.0 * (w * z + x * y)
    cos_yaw = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(sin_yaw, cos_yaw)
