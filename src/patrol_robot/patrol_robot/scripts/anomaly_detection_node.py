import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np

class AnomalyDetectionNode(Node):
    def __init__(self):
        super().__init__('anomaly_detection_node')
        self.bridge = CvBridge()  # ROS图像转OpenCV图像
        # 订阅相机图像话题
        self.image_sub = self.create_subscription(
            Image, 'camera/image_raw', self.image_cb, 10)
        self.get_logger().info("异常检测节点启动！蓝色=正常，红色=异常")

    def image_cb(self, msg):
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
