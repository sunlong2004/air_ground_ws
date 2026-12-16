from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    config = PathJoinSubstitution([
        FindPackageShare('ag_px4_bridge'),
        'config',
        'px4_bridge.yaml',
    ])

    return LaunchDescription([
        DeclareLaunchArgument('px4_namespace', default_value=''),
        DeclareLaunchArgument('control_enabled', default_value='false'),
        DeclareLaunchArgument('auto_offboard', default_value='false'),
        DeclareLaunchArgument('auto_arm', default_value='false'),
        DeclareLaunchArgument('publish_rate_hz', default_value='20.0'),
        Node(
            package='ag_px4_bridge',
            executable='px4_bridge',
            name='ag_px4_bridge',
            output='screen',
            parameters=[
                config,
                {
                    'px4_namespace': LaunchConfiguration('px4_namespace'),
                    'publish_rate_hz': ParameterValue(
                        LaunchConfiguration('publish_rate_hz'),
                        value_type=float,
                    ),
                    'control_enabled': ParameterValue(
                        LaunchConfiguration('control_enabled'),
                        value_type=bool,
                    ),
                    'auto_offboard': ParameterValue(
                        LaunchConfiguration('auto_offboard'),
                        value_type=bool,
                    ),
                    'auto_arm': ParameterValue(
                        LaunchConfiguration('auto_arm'),
                        value_type=bool,
                    ),
                },
            ],
        ),
    ])
