from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.descriptions import ComposableNode
from launch_ros.actions import ComposableNodeContainer
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory
import os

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
    
    # 4. 导航配置路径（显式指定，确保能找到）
    nav2_params_path = os.path.join(robot_pkg_dir, 'config', 'nav2_params.yaml')
    empty_map_yaml_path = os.path.join(robot_pkg_dir, 'config', 'empty_map.yaml')

    # 5. 手动创建 Nav2 容器，显式传递 map_server 的 yaml_filename
    nav2_container = ComposableNodeContainer(
        name='nav2_container',
        namespace='',
        package='rclcpp_components',
        executable='component_container_isolated',
        composable_node_descriptions=[
            # 显式启动 map_server，指定 yaml_filename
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
                parameters=[nav2_params_path]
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
            # 启动生命周期管理器
            ComposableNode(
                package='nav2_lifecycle_manager',
                plugin='nav2_lifecycle_manager::LifecycleManager',
                name='lifecycle_manager_navigation',
                parameters=[{'use_sim_time': True, 
                             'autostart': True,
                             'node_names': ['map_server', 'amcl', 'controller_server', 'planner_server', 'bt_navigator']}]
            )
        ],
        output='screen'
    )

    return LaunchDescription([
        # 延迟启动 Gazebo（避免和导航节点冲突）
        TimerAction(
            period=1.0,
            actions=[
                IncludeLaunchDescription(
                    PythonLaunchDescriptionSource(
                        os.path.join(gazebo_pkg_dir, 'launch', 'gazebo.launch.py')
                    ),
                    launch_arguments={'world': world_path, 'use_sim_time': 'True'}.items()
                )
            ]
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
        
        # 启动Nav2容器（手动配置，核心修复）
        nav2_container,
        
        # 启动巡检节点
        Node(
            package='patrol_robot',
            executable='patrol_node',
            name='patrol_node',
            parameters=[{'use_sim_time': True}],
            output='screen'
        ),
        
        # 启动异常检测节点
        Node(
            package='patrol_robot',
            executable='anomaly_detection_node',
            name='anomaly_detection_node',
            parameters=[{'use_sim_time': True}],
            output='screen'
        ),
        
        # 启动避障节点
        Node(
            package='patrol_robot',
            executable='obstacle_avoidance_node',
            name='obstacle_avoidance_node',
            parameters=[{'use_sim_time': True}],
            output='screen'
        )
    ])