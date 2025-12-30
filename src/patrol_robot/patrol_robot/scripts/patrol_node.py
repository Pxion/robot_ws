import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped,Pose, Point, Quaternion
from std_msgs.msg import Header
import time

class PatrolNode(Node):
    def __init__(self):
        super().__init__('patrol_node')
        self.get_logger().info("巡检节点启动！将按顺序遍历5个标记点")
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        goal_pose = PoseStamped()
        # 构造 Header
        goal_pose.header = Header()
        goal_pose.header.frame_id = 'map'  # 设置坐标系
        goal_pose.header.stamp = self.get_clock().now().to_msg()  # 设置时间戳（可选）
        
        # 构造 Position（位置）
        goal_pose.pose.position = Point()
        goal_pose.pose.position.x = -13.0
        goal_pose.pose.position.y = 8.0
        goal_pose.pose.position.z = 0.0
        
        # 构造 Orientation（姿态，w=1.0 表示无旋转）
        goal_pose.pose.orientation = Quaternion()
        goal_pose.pose.orientation.w = 1.0
        goal_pose.pose.orientation.x = 0.0
        goal_pose.pose.orientation.y = 0.0
        goal_pose.pose.orientation.z = 0.0
        
        # 开始巡检
        self.start_patrol()

    def start_patrol(self):
        # 等待Nav2导航服务启动
        self.nav_client.wait_for_server()
        # 遍历所有标记点
        for i, target_pose in enumerate(self.patrol_points):
            self.get_logger().info(f"前往第{i+1}个巡检点...")
            # 发送导航目标
            goal_msg = NavigateToPose.Goal(pose=target_pose)
            self.nav_client.send_goal_async(goal_msg, feedback_callback=self.feedback_cb)
            # 等待到达目标点
            self.nav_client.wait_for_result()
            # 到达后停留2秒，输出提示
            self.get_logger().info(f"✅ 到达第{i+1}个巡检点！停留2秒...")
            time.sleep(2)

    def feedback_cb(self, feedback_msg):
        # 导航过程中输出距离信息
        distance = feedback_msg.feedback.distance_remaining
        self.get_logger().info(f"距离目标点：{distance:.2f}m")

def main(args=None):
    rclpy.init(args=args)
    node = PatrolNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
