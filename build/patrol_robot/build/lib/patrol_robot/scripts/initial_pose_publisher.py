import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseWithCovarianceStamped
from geometry_msgs.msg import Pose, Point, Quaternion

class InitialPosePublisher(Node):
    def __init__(self):
        super().__init__('initial_pose_publisher')
        
        # 声明参数（使用launch文件中设置的初始位置）
        self.declare_parameter('initial_x', -8.54)
        self.declare_parameter('initial_y', 8.94)
        self.declare_parameter('initial_z', 0.0)
        self.declare_parameter('initial_yaw', 0.0)
        
        # 获取参数
        initial_x = self.get_parameter('initial_x').value
        initial_y = self.get_parameter('initial_y').value
        initial_z = self.get_parameter('initial_z').value
        initial_yaw = self.get_parameter('initial_yaw').value
        
        # 创建发布者
        self.publisher = self.create_publisher(PoseWithCovarianceStamped, '/initialpose', 10)
        
        # 创建初始位姿消息
        msg = PoseWithCovarianceStamped()
        msg.header.frame_id = 'map'
        msg.header.stamp = self.get_clock().now().to_msg()
        
        msg.pose.pose.position = Point(x=initial_x, y=initial_y, z=initial_z)
        msg.pose.pose.orientation = Quaternion(x=0.0, y=0.0, z=0.0, w=1.0)
        
        # 设置协方差
        msg.pose.covariance = [0.25, 0.0, 0.0, 0.0, 0.0, 0.0,
                               0.0, 0.25, 0.0, 0.0, 0.0, 0.0,
                               0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                               0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                               0.0, 0.0, 0.0, 0.0, 0.0, 0.0,
                               0.0, 0.0, 0.0, 0.0, 0.0, 0.06853891945200942]
        
        # 发布一次后退出
        self.get_logger().info(f'发布AMCL初始位姿: x={initial_x}, y={initial_y}')
        self.publisher.publish(msg)
        self.get_logger().info('初始位姿发布完成，节点即将退出...')
        
        # 延迟关闭节点
        self.timer = self.create_timer(1.0, self.shutdown_node)
        
    def shutdown_node(self):
        self.destroy_node()
        rclpy.shutdown()

def main(args=None):
    rclpy.init(args=args)
    node = InitialPosePublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()