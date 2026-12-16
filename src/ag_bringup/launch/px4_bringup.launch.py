from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    system_launch = PathJoinSubstitution(
        [FindPackageShare('ag_bringup'), 'launch', 'system.launch.py']
    )
    bridge_launch = PathJoinSubstitution(
        [FindPackageShare('ag_px4_bridge'), 'launch', 'px4_bridge.launch.py']
    )

    return LaunchDescription([
        DeclareLaunchArgument('monitor', default_value='true'),
        DeclareLaunchArgument('control_enabled', default_value='false'),
        DeclareLaunchArgument('auto_offboard', default_value='false'),
        DeclareLaunchArgument('auto_arm', default_value='false'),
        DeclareLaunchArgument('use_mock_control', default_value='false'),
        DeclareLaunchArgument('px4_namespace', default_value=''),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(bridge_launch),
            launch_arguments={
                'control_enabled': LaunchConfiguration('control_enabled'),
                'auto_offboard': LaunchConfiguration('auto_offboard'),
                'auto_arm': LaunchConfiguration('auto_arm'),
                'px4_namespace': LaunchConfiguration('px4_namespace'),
            }.items(),
        ),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(system_launch),
            launch_arguments={
                'use_gazebo': 'false',
                'monitor': LaunchConfiguration('monitor'),
                'use_mock_uav': 'false',
                'use_mock_control': LaunchConfiguration('use_mock_control'),
            }.items(),
        ),
    ])
