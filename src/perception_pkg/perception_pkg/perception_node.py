import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import Float32MultiArray
from cv_bridge import CvBridge
from ultralytics import YOLO
import cv2
import os

class PerceptionNode(Node):
    def __init__(self):
        super().__init__('perception_node')
        
        # 1. 使用绝对路径加载模型，防止 launch 或不同目录下运行时找不到权重
        model_path = os.path.expanduser('~/carla_ros2_auto_drive/yolo11n.pt')
        try:
            # 如果你有显卡就用 cuda，没有会自动切到 cpu
            self.model = YOLO(model_path).to('cuda')
            self.get_logger().info(f"✅ 成功加载 YOLO 模型: {model_path}")
        except Exception as e:
            self.get_logger().error(f"❌ 模型加载失败: {e}")
            # 尝试回退到普通加载
            self.model = YOLO("yolo11n.pt")

        self.bridge = CvBridge()
        
        # 2. 订阅话题已对齐为你的 ros2 topic list 结果
        self.sub = self.create_subscription(
            Image, 
            '/carla/camera/image', 
            self.img_callback, 
            10)
        
        # 3. 发布检测数据
        self.pub = self.create_publisher(Float32MultiArray, '/perception/obstacles', 10)
        
        self.get_logger().info("🚀 感知节点已就绪，正在监听话题: /carla/camera/image")

    def img_callback(self, msg):
        try:
            # 将 ROS 图像转为 OpenCV 格式
            cv_img = self.bridge.imgmsg_to_cv2(msg, "bgr8")
            
            # 运行推理 (stream=True 可以更省内存)
            results = self.model.predict(cv_img, conf=0.4, verbose=False)
            
            # 用于窗口显示的标注图
            annotated_frame = results[0].plot()

            for box in results[0].boxes:
                # 类别过滤: 0: person, 2: car, 3: motorcycle, 5: bus, 7: truck
                if int(box.cls[0]) in [0, 2, 3, 5, 7]:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    h, w = cv_img.shape[:2]
                    
                    # 特征提取
                    bottom_y = float(y2 / h)
                    area_pct = float(((x2 - x1) * (y2 - y1)) / (h * w))
                    center_x = float(((x1 + x2) / 2) / w)
                    
                    # 发布数据
                    obs_msg = Float32MultiArray()
                    obs_msg.data = [bottom_y, area_pct, center_x]
                    self.pub.publish(obs_msg)

            # 4. 关键：显示窗口
            cv2.imshow("CARLA YOLOv11 Detection", annotated_frame)
            # 必须加 waitKey 窗口才会刷新
            cv2.waitKey(1)

        except Exception as e:
            self.get_logger().error(f"处理图像时出错: {e}")

def main(args=None):
    rclpy.init(args=args)
    node = PerceptionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
