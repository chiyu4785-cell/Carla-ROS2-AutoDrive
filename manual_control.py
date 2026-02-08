import carla
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import numpy as np
import cv2

class CarlaManualControl(Node):
    def __init__(self):
        super().__init__('carla_manual_control')
        self.client = carla.Client('localhost', 2000)
        self.client.set_timeout(10.0)
        self.world = self.client.get_world()
        self.bridge = CvBridge()
        
        # 1. 生成车辆 (Model 3)
        blueprint_library = self.world.get_blueprint_library()
        vehicle_bp = blueprint_library.find('vehicle.tesla.model3')
        spawn_point = self.world.get_map().get_spawn_points()[0]
        self.vehicle = self.world.spawn_actor(vehicle_bp, spawn_point)
        self.get_logger().info("✅ 车辆已生成")

        # 2. 生成相机并挂载
        camera_bp = blueprint_library.find('sensor.camera.rgb')
        camera_bp.set_attribute('image_size_x', '640')
        camera_bp.set_attribute('image_size_y', '480')
        camera_transform = carla.Transform(carla.Location(x=1.5, z=2.4))
        self.camera = self.world.spawn_actor(camera_bp, camera_transform, attach_to=self.vehicle)
        
        # 3. 定义 ROS2 发布者 (匹配你的感知节点话题)
        self.image_pub = self.create_publisher(Image, '/carla/camera/image', 10)
        
        # 4. 监听相机数据并转换发布
        self.camera.listen(lambda image: self.process_img(image))
        
        # 5. 设置车辆自动驾驶 (让它先自己跑起来)
        self.vehicle.set_autopilot(True)

    def process_img(self, image):
        # 将 CARLA 原始数据转为 Numpy 数组
        array = np.frombuffer(image.raw_data, dtype=np.dtype("uint8"))
        array = np.reshape(array, (image.height, image.width, 4))
        array = array[:, :, :3] # 去掉 Alpha 通道，保留 BGR
        
        # 将 OpenCV 格式转为 ROS2 Image 消息
        img_msg = self.bridge.cv2_to_imgmsg(array, encoding="bgr8")
        self.image_pub.publish(img_msg)

    def destroy(self):
        self.camera.destroy()
        self.vehicle.destroy()

def main():
    rclpy.init()
    node = CarlaManualControl()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.get_logger().info("正在销毁车辆...")
    finally:
        node.destroy()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
