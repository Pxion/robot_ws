import rclpy
from rclpy.node import Node
import tf2_ros
from geometry_msgs.msg import TransformStamped
import threading
import time

class TFChecker(Node):
    def __init__(self):
        super().__init__('tf_checker')
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.timer = self.create_timer(2.0, self.check_tf_tree)
        self.get_logger().info("TF检查节点启动")

    def check_tf_tree(self):
        try:
            # 检查map到base_link的变换
            transform = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time())
            self.get_logger().info("✅ TF树连接正常: map → base_link")
            
            # 检查odom到base_link的变换
            try:
                transform_odom = self.tf_buffer.lookup_transform('odom', 'base_link', rclpy.time.Time())
                self.get_logger().info("✅ TF树连接正常: odom → base_link")
            except:
                self.get_logger().warn("❌ 缺少odom → base_link变换")
                
        except tf2_ros.LookupException:
            self.get_logger().error("❌ TF树连接失败: map和base_link不在同一树中")
        except tf2_ros.ExtrapolationException:
            self.get_logger().warn("⚠️ TF变换时间戳外推")
        except Exception as e:
            self.get_logger().error(f"TF检查错误: {str(e)}")

def main(args=None):
    rclpy.init(args=args)
    node = TFChecker()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()