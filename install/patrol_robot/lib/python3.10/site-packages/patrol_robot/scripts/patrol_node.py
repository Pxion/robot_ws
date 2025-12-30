import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
from geometry_msgs.msg import PoseStamped,Pose, Point, Quaternion
from std_msgs.msg import Header
import time

class PatrolNode(Node):
    # 定义5个巡检点（按顺序：起始点->point1->point2->point3->point4->point5）
    patrol_points = [
        PoseStamped(header=Header(frame_id='map'), pose=Pose(position=Point(x=4.413210, y=2.744300, z=0.0), orientation=Quaternion(w=1.0))),
        PoseStamped(header=Header(frame_id='map'), pose=Pose(position=Point(x=6.341300, y=-2.113700, z=0.0), orientation=Quaternion(w=1.0))),
        PoseStamped(header=Header(frame_id='map'), pose=Pose(position=Point(x=-0.890100, y=2.076680, z=0.0), orientation=Quaternion(w=1.0))),
        PoseStamped(header=Header(frame_id='map'), pose=Pose(position=Point(x=4.301800, y=0.593300, z=0.0), orientation=Quaternion(w=1.0))),
        PoseStamped(header=Header(frame_id='map'), pose=Pose(position=Point(x=-13.980800, y=2.558770, z=0.0), orientation=Quaternion(w=1.0))),
    ]

    def __init__(self):
        super().__init__('patrol_node')
        self.get_logger().info("巡检节点启动！将按顺序遍历5个标记点")
        self.nav_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
        # 开始巡检
        self.start_patrol()

    def start_patrol(self):
        # 等待Nav2导航服务启动，增加重试机制
        self.get_logger().info("等待导航服务启动...")
        
        max_retries = 20
        retry_count = 0
        while retry_count < max_retries:
            if self.nav_client.wait_for_server(timeout_sec=5.0):
                self.get_logger().info("导航服务已就绪，开始巡检")
                self.execute_patrol()  # 调用执行巡检的方法
                return
            else:
                retry_count += 1
                self.get_logger().warn(f"导航服务未就绪，重试 {retry_count}/{max_retries}...")
        
        self.get_logger().error("导航服务启动失败，将在5秒后重新尝试")
        # 设置定时器重新尝试
        self.create_timer(5.0, self.start_patrol)

    def execute_patrol(self):
        """执行巡检任务"""
        # 遍历所有标记点
        for i, target_pose in enumerate(self.patrol_points):
            self.get_logger().info(f"前往第{i+1}个巡检点...")
            # 发送导航目标
            goal_msg = NavigateToPose.Goal(pose=target_pose)
            future = self.nav_client.send_goal_async(goal_msg, feedback_callback=self.feedback_cb)
            
            # 等待目标发送完成
            rclpy.spin_until_future_complete(self, future)
            goal_handle = future.result()
            
            if not goal_handle.accepted:
                self.get_logger().error(f"第{i+1}个巡检点目标被拒绝")
                continue
                
            self.get_logger().info(f"第{i+1}个巡检点目标已接受")
            
            # 等待导航完成
            result_future = goal_handle.get_result_async()
            rclpy.spin_until_future_complete(self, result_future, timeout_sec=60.0)
            
            if result_future.done():
                result = result_future.result().result
                self.get_logger().info(f"✅ 到达第{i+1}个巡检点！停留2秒...")
                time.sleep(2)
            else:
                self.get_logger().warn(f"第{i+1}个巡检点导航超时")
        
        # 巡检完成后重新开始
        self.get_logger().info("巡检完成，重新开始...")
        self.create_timer(2.0, self.execute_patrol)

    def check_nav2_components(self):
        """检查Nav2各组件状态"""
        self.get_logger().info("检查Nav2组件状态...")
        # 这里可以添加检查其他导航组件状态的逻辑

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