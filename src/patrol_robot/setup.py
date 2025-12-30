from setuptools import find_packages, setup
import os
package_name = 'patrol_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'),
        	[os.path.join('patrol_robot/launch', 'patrol_robot_launch.py')]),
    	(os.path.join('share', package_name, 'urdf'),
        	[os.path.join('patrol_robot/urdf', 'patrol_robot.urdf')]),
    	(os.path.join('share', package_name, 'world'),
        	[os.path.join('patrol_robot/world', 'patrol_world.sdf')]),
    	(os.path.join('share', package_name, 'config'),
        	[os.path.join('patrol_robot/config', 'nav2_params.yaml'),
            os.path.join('patrol_robot/config', 'empty_map.yaml'),
            os.path.join('patrol_robot/config', 'empty_map.png')
            ]),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='pxion',
    maintainer_email='pxion@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'patrol_node = patrol_robot.scripts.patrol_node:main',
            'anomaly_detection_node = patrol_robot.scripts.anomaly_detection_node:main',
            'obstacle_avoidance_node = patrol_robot.scripts.obstacle_avoidance_node:main',
            'initial_pose_publisher = patrol_robot.scripts.initial_pose_publisher:main',
            'map_status_checker = patrol_robot.scripts.map_status_checker:main', 
            'tf_checker = patrol_robot.tf_checker:main',
        ],
    },
)

