from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    system_launch = PathJoinSubstitution(
        [FindPackageShare('ag_bringup'), 'launch', 'system.launch.py']
    )

    return LaunchDescription([
        DeclareLaunchArgument('monitor', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(system_launch),
            launch_arguments={
                'use_gazebo': 'false',
                'monitor': LaunchConfiguration('monitor'),
            }.items(),
        ),
    ])
