from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    config = PathJoinSubstitution(
        [FindPackageShare('ag_bringup'), 'config', 'mock.yaml']
    )
    world_launch = PathJoinSubstitution(
        [FindPackageShare('ag_sim_world'), 'launch', 'gazebo_world.launch.py']
    )
    modules_launch = PathJoinSubstitution(
        [FindPackageShare('ag_bringup'), 'launch', 'modules.launch.py']
    )

    declarations = [
        DeclareLaunchArgument('use_gazebo', default_value='true'),
        DeclareLaunchArgument('monitor', default_value='true'),
        DeclareLaunchArgument('use_external_modules', default_value='false'),
        DeclareLaunchArgument('use_mock_uav', default_value='true'),
        DeclareLaunchArgument('use_mock_ugv', default_value='true'),
        DeclareLaunchArgument('use_mock_perception', default_value='true'),
        DeclareLaunchArgument('use_mock_estimation', default_value='true'),
        DeclareLaunchArgument('use_mock_control', default_value='true'),
        DeclareLaunchArgument('use_mock_rendezvous', default_value='true'),
        DeclareLaunchArgument('use_mock_mission', default_value='true'),
        DeclareLaunchArgument('use_mock_network', default_value='true'),
    ]

    mock_specs = [
        ('use_mock_uav', 'mock_uav', 'mock_uav'),
        ('use_mock_ugv', 'mock_ugv', 'mock_ugv'),
        ('use_mock_perception', 'mock_perception', 'mock_perception'),
        ('use_mock_estimation', 'mock_estimator', 'mock_estimator'),
        ('use_mock_control', 'mock_control', 'mock_control'),
        ('use_mock_rendezvous', 'mock_rendezvous', 'mock_rendezvous'),
        ('use_mock_mission', 'mock_mission', 'mock_mission'),
        ('use_mock_network', 'mock_network', 'mock_network'),
    ]
    mock_nodes = [
        Node(
            package='ag_bringup',
            executable=executable,
            name=node_name,
            output='screen',
            parameters=[config],
            condition=IfCondition(LaunchConfiguration(argument)),
        )
        for argument, executable, node_name in mock_specs
    ]

    actions = declarations + [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(world_launch),
            condition=IfCondition(LaunchConfiguration('use_gazebo')),
        ),
        *mock_nodes,
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(modules_launch),
            condition=IfCondition(
                LaunchConfiguration('use_external_modules')
            ),
        ),
        Node(
            package='ag_bringup',
            executable='topic_monitor',
            name='topic_monitor',
            output='screen',
            parameters=[{'report_period_sec': 5.0}],
            condition=IfCondition(LaunchConfiguration('monitor')),
        ),
    ]

    return LaunchDescription(actions)
