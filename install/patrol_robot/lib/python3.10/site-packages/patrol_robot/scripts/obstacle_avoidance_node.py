import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
from geometry_msgs.msg import Twist

class ObstacleAvoidanceNode(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance_node')
        # 订阅超声传感器距离话题
        self.ultrasonic_sub = self.create_subscription(
            Range, 'ultrasonic/range', self.ultrasonic_cb, 10)
        # 发布速度指令（紧急避障用）
        self.vel_pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.obstacle_distance = 2.0  # 避障阈值（2m内检测到障碍物）
        self.get_logger().info("避障节点启动！2m内检测到障碍物将自动避让")

    def ultrasonic_cb(self, msg):
        # 获取超声传感器检测距离
        distance = msg.range
        # 紧急避障逻辑（如果距离<阈值，发送停止指令，Nav2会重新规划路径）
        if distance < self.obstacle_distance and distance > 0.05:  # 0.05是最小检测距离
            self.get_logger().info(f"🚨 检测到障碍物！距离：{distance:.2f}m，正在避让...")
            # 发送停止指令
            vel_msg = Twist()
            vel_msg.linear.x = 0.0
            vel_msg.angular.z = 0.5  # 原地旋转，寻找无障碍物路径
            self.vel_pub.publish(vel_msg)

def main(args=None):
    rclpy.init(args=args)
    node = ObstacleAvoidanceNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
