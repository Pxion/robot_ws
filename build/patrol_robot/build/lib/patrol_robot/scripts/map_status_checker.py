import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid
import tf2_ros
from geometry_msgs.msg import TransformStamped

class MapStatusChecker(Node):
    def __init__(self):
        super().__init__('map_status_checker')
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.timer = self.create_timer(2.0, self.check_status)  # 只保留一个定时器
        self.map_received = False
        self.map_data = None
        self.get_logger().info("地图状态检查节点启动")

    def check_status(self):
        # 检查地图数据
        self.check_map_data()
        # 检查TF树连接
        self.check_tf_connection()

    def check_map_data(self):
        # 检查地图订阅状态
        if not self.map_received:
            self.get_logger().warn("等待地图数据...")
        else:
            self.get_logger().info(f"✅ 地图服务器正常！地图尺寸: {self.map_data.info.width}x{self.map_data.info.height}, 分辨率: {self.map_data.info.resolution}")

    def map_callback(self, msg):
        self.map_data = msg
        if not self.map_received:
            self.map_received = True
            self.get_logger().info(f"✅ 地图服务器正常！地图尺寸: {msg.info.width}x{msg.info.height}, 分辨率: {msg.info.resolution}")

    def check_tf_connection(self):
        try:
            # 检查map到base_link的变换
            transform = self.tf_buffer.lookup_transform('map', 'base_link', rclpy.time.Time(), timeout=rclpy.duration.Duration(seconds=1.0))
            self.get_logger().info("✅ TF变换正常：map → base_link")
            
            # 检查odom到base_link的变换
            try:
                transform_odom = self.tf_buffer.lookup_transform('odom', 'base_link', rclpy.time.Time(), timeout=rclpy.duration.Duration(seconds=1.0))
                self.get_logger().info("✅ TF变换正常：odom → base_link")
            except:
                self.get_logger().warn("⚠️ 等待odom → base_link变换...")
                
        except tf2_ros.LookupException:
            self.get_logger().warn("等待地图数据...")
        except tf2_ros.ExtrapolationException:
            self.get_logger().warn("TF变换时间戳外推")
        except Exception as e:
            self.get_logger().error(f"TF检查错误: {str(e)}")

def main():
    rclpy.init()
    node = MapStatusChecker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()