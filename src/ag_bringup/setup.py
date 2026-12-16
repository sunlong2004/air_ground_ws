from glob import glob
import os

from setuptools import setup

package_name = 'ag_bringup'

setup(
    name=package_name,
    version='1.0.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='air_ground_ws maintainers',
    maintainer_email='air_ground@example.com',
    description='System bringup, mock modules and runtime checks.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'mock_uav = ag_bringup.mock_uav:main',
            'mock_ugv = ag_bringup.mock_ugv:main',
            'mock_perception = ag_bringup.mock_perception:main',
            'mock_estimator = ag_bringup.mock_estimator:main',
            'mock_control = ag_bringup.mock_control:main',
            'mock_rendezvous = ag_bringup.mock_rendezvous:main',
            'mock_mission = ag_bringup.mock_mission:main',
            'mock_network = ag_bringup.mock_network:main',
            'topic_monitor = ag_bringup.topic_monitor:main',
        ],
    },
)
