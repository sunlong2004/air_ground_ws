import math

import pytest

from ag_px4_bridge.transforms import (
    enu_to_px4_ned,
    enu_yaw_to_px4_heading,
    px4_heading_to_enu_yaw,
    px4_ned_to_enu,
    px4_quaternion_frd_ned_to_flu_enu,
    quaternion_to_yaw_xyzw,
    wrap_pi,
)


def test_position_round_trip():
    ned = (1.0, 2.0, -3.0)
    enu = px4_ned_to_enu(ned)
    assert enu == pytest.approx((2.0, 1.0, 3.0))
    assert enu_to_px4_ned(enu) == pytest.approx(ned)


def test_heading_round_trip():
    heading = 0.73
    assert enu_yaw_to_px4_heading(
        px4_heading_to_enu_yaw(heading)
    ) == pytest.approx(heading)


def test_north_heading_maps_to_ros_east_axis():
    assert px4_heading_to_enu_yaw(0.0) == pytest.approx(math.pi / 2.0)


def test_px4_identity_attitude_maps_to_ros_yaw():
    quaternion = px4_quaternion_frd_ned_to_flu_enu((1.0, 0.0, 0.0, 0.0))
    assert quaternion_to_yaw_xyzw(quaternion) == pytest.approx(math.pi / 2.0)


def test_px4_east_heading_maps_to_ros_identity_attitude():
    quaternion = px4_quaternion_frd_ned_to_flu_enu(
        (math.sqrt(0.5), 0.0, 0.0, math.sqrt(0.5))
    )
    assert quaternion_to_yaw_xyzw(quaternion) == pytest.approx(0.0)


def test_zero_quaternion_falls_back_to_identity():
    assert px4_quaternion_frd_ned_to_flu_enu(
        (0.0, 0.0, 0.0, 0.0)
    ) == pytest.approx((0.0, 0.0, 0.0, 1.0))


def test_wrap_pi():
    expected = -math.pi + 0.1
    assert wrap_pi(3.0 * math.pi + 0.1) == pytest.approx(expected)
