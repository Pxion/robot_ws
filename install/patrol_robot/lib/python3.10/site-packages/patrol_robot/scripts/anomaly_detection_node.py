import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np
from geometry_msgs.msg import PoseStamped
import tf2_ros
from geometry_msgs.msg import TransformStamped

class AnomalyDetectionNode(Node):
    def __init__(self):
        super().__init__('anomaly_detection_node')
        self.bridge = CvBridge()
        self.image_sub = self.create_subscription(
            Image, 'camera/image_raw', self.image_cb, 10)
        
        # 添加机器人位置检查
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        
        # 巡检点位置（根据patrol_node中的巡检点设置）
        self.patrol_points = [
            (4.413210, 2.744300),   # point1
            (6.341300, -2.113700),  # point2
            (-0.890100, 2.076680),  # point3
            (4.301800, 0.593300),   # point4
            (-13.980800, 2.558770)  # point5
        ]
        
        self.current_patrol_index = 0
        self.near_patrol_point = False
        self.get_logger().info("异常检测节点启动！蓝色=正常，红色=异常")
        
        # 定时检查机器人位置
        self.timer = self.create_timer(1.0, self.check_robot_position)

    def check_robot_position(self):
        """检查机器人是否接近巡检点"""
        try:
            # 获取机器人当前位置
            transform = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
            robot_x = transform.transform.translation.x
            robot_y = transform.transform.translation.y
            
            # 检查是否接近当前巡检点
            if self.current_patrol_index < len(self.patrol_points):
                target_x, target_y = self.patrol_points[self.current_patrol_index]
                distance = ((robot_x - target_x)**2 + (robot_y - target_y)**2)**0.5
                
                if distance < 1.0:  # 距离小于1米视为接近巡检点
                    if not self.near_patrol_point:
                        self.get_logger().info(f"接近第{self.current_patrol_index+1}个巡检点，开始异常检测")
                        self.near_patrol_point = True
                else:
                    if self.near_patrol_point:
                        self.get_logger().info(f"离开第{self.current_patrol_index+1}个巡检点")
                        self.near_patrol_point = False
                        self.current_patrol_index += 1  # 移动到下一个巡检点
                        
        except:
            pass  # TF变换暂时不可用是正常的

    def image_cb(self, msg):
        # 只有在接近巡检点时才进行异常检测
        if not self.near_patrol_point:
            return
        
        # 1. ROS图像转OpenCV图像
        cv_img = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        # 2. 颜色识别（检测蓝色和红色）
        hsv_img = cv2.cvtColor(cv_img, cv2.COLOR_BGR2HSV)
        
        # 蓝色范围（标记点正常颜色）
        blue_low = np.array([100, 120, 80])
        blue_high = np.array([140, 255, 255])
        blue_mask = cv2.inRange(hsv_img, blue_low, blue_high)
        
        # 红色范围（标记点异常颜色）
        red_low1 = np.array([0, 120, 80])
        red_high1 = np.array([10, 255, 255])
        red_low2 = np.array([160, 120, 80])
        red_high2 = np.array([180, 255, 255])
        red_mask = cv2.inRange(hsv_img, red_low1, red_high1) | cv2.inRange(hsv_img, red_low2, red_high2)
        
        # 3. 计算颜色面积（判断是否检测到标记点）
        blue_area = cv2.countNonZero(blue_mask)
        red_area = cv2.countNonZero(red_mask)
        
        # 4. 输出检测结果（面积>500视为有效检测）
        if blue_area > 500:
            self.get_logger().info("📊 巡检点状态：正常")
        elif red_area > 500:
            self.get_logger().info("⚠️  巡检点状态：异常")

def main(args=None):
    rclpy.init(args=args)
    node = AnomalyDetectionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()