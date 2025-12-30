from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.descriptions import ComposableNode
from launch_ros.actions import ComposableNodeContainer
from launch.actions import IncludeLaunchDescription, TimerAction, RegisterEventHandler
from launch.event_handlers import OnProcessExit
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os
from launch.substitutions import PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # 1. 获取各包路径
    robot_pkg_dir = get_package_share_directory('patrol_robot')
    gazebo_pkg_dir = get_package_share_directory('gazebo_ros')
    
    # 2. 机器人模型路径
    urdf_path = os.path.join(robot_pkg_dir, 'urdf', 'patrol_robot.urdf')
    with open(urdf_path, 'r') as f:
        robot_desc = f.read()
    
    # 3. 仿真环境路径
    world_path = os.path.join(robot_pkg_dir, 'world', 'patrol_world.sdf')

    # 4. 导航配置路径
    nav2_params_path = os.path.join(robot_pkg_dir, 'config', 'nav2_params.yaml')
    empty_map_yaml_path = os.path.join(robot_pkg_dir, 'config', 'empty_map.yaml')

    # 5. 机器人初始位置
    initial_pose_x = -8.54
    initial_pose_y = 8.94

    # 创建Nav2容器
    nav2_container = ComposableNodeContainer(
        name='nav2_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container',
        composable_node_descriptions=[
            # 启动地图服务器
            ComposableNode(
                package='nav2_map_server',
                plugin='nav2_map_server::MapServer',
                name='map_server',
                parameters=[{'yaml_filename': empty_map_yaml_path, 'use_sim_time': True}]
            ),
            # 启动 AMCL 定位
            ComposableNode(
                package='nav2_amcl',
                plugin='nav2_amcl::AmclNode',
                name='amcl',
                parameters=[nav2_params_path, {
                    'use_sim_time': True,
                    'set_initial_pose': True,
                    'initial_pose.x': initial_pose_x,
                    'initial_pose.y': initial_pose_y,
                    'initial_pose.yaw': 0.0
                }],
                remappings=[('/scan', '/scan')]
            ),
            # 启动控制器
            ComposableNode(
                package='nav2_controller',
                plugin='nav2_controller::ControllerServer',
                name='controller_server',
                parameters=[nav2_params_path],
                remappings=[('/cmd_vel', '/robot/cmd_vel')]
            ),
            # 启动规划器
            ComposableNode(
                package='nav2_planner',
                plugin='nav2_planner::PlannerServer',
                name='planner_server',
                parameters=[nav2_params_path]
            ),
            # 启动行为树导航器
            ComposableNode(
                package='nav2_bt_navigator',
                plugin='nav2_bt_navigator::BtNavigator',
                name='bt_navigator',
                parameters=[nav2_params_path]
            ),
            # 启动行为服务器
            ComposableNode(
                package='nav2_behaviors',
                plugin='behavior_server::BehaviorServer',
                name='behavior_server',
                parameters=[nav2_params_path]
            ),
            # 启动生命周期管理器
            ComposableNode(
                package='nav2_lifecycle_manager',
                plugin='nav2_lifecycle_manager::LifecycleManager',
                name='lifecycle_manager_navigation',
                parameters=[{'use_sim_time': True, 
                             'autostart': True,
                             'node_names': ['map_server', 'amcl', 'controller_server', 'planner_server', 'bt_navigator', 'behavior_server']}]
            )
        ],
        output='screen'
    )

    return LaunchDescription([
        # 先启动Gazebo
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                os.path.join(gazebo_pkg_dir, 'launch', 'gazebo.launch.py')
            ),
            launch_arguments={'world': world_path, 'use_sim_time': 'True'}.items()
        ),

        # 发布机器人模型
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_desc, 'use_sim_time': True}],
            output='screen'
        ),

        # 启动Joint状态发布
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
            output='screen'
        ),

        # 延迟生成机器人（在Gazebo启动后）
        TimerAction(
            period=3.0,
            actions=[
                Node(
                    package='gazebo_ros',
                    executable='spawn_entity.py',
                    arguments=[
                        '-entity', 'patrol_robot',
                        '-topic', 'robot_description',
                        '-x', str(initial_pose_x),
                        '-y', str(initial_pose_y),
                        '-z', '0.0',
                        '-Y', '0.0'
                    ],
                    output='screen'
                )
            ]
        ),

        # 延迟启动Nav2容器（等待机器人和TF建立）
        TimerAction(
            period=5.0,
            actions=[nav2_container]
        ),

        # 添加静态TF发布器，确保map到odom的初始变换
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            name='static_map_to_odom',
            arguments=['0', '0', '0', '0', '0', '0', 'map', 'odom'],
            parameters=[{'use_sim_time': True}],
            output='screen'
        ),

        # 延迟启动巡检节点（等待Nav2和AMCL完全就绪）
        TimerAction(
            period=10.0,
            actions=[
                Node(
                    package='patrol_robot',
                    executable='patrol_node',
                    name='patrol_node',
                    parameters=[{'use_sim_time': True}],
                    output='screen'
                )
            ]
        )
    ])