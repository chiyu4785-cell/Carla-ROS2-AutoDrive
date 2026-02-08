import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped, Twist
import carla
import math

class LocalizationNode(Node):
    def __init__(self):
        super().__init__('localization_node')
        # 连接 CARLA
        self.client = carla.Client('localhost', 2000)
        self.world = self.client.get_world()
        
        # 假设自车 ID 已知，或者通过角色名查找
        self.vehicle = None
        for actor in self.world.get_actors().filter('vehicle.*'):
            if actor.attributes.get('role_name') == 'hero' or 'tesla' in actor.type_id:
                self.vehicle = actor
                break

        # 发布者：发布车辆位置和速度
        self.pose_pub = self.create_publisher(PoseStamped, '/ego_vehicle/pose', 10)
        self.vel_pub = self.create_publisher(Twist, '/ego_vehicle/velocity', 10)
        
        self.timer = self.create_timer(0.05, self.timer_callback) # 20Hz

    def timer_callback(self):
        if self.vehicle is None: return
        
        transform = self.vehicle.get_transform()
        velocity = self.vehicle.get_velocity()

        # 封装 Pose
        pose_msg = PoseStamped()
        pose_msg.header.stamp = self.get_clock().now().to_msg()
        pose_msg.pose.position.x = transform.location.x
        pose_msg.pose.position.y = transform.location.y
        pose_msg.pose.orientation.z = transform.rotation.yaw # 简化处理
        
        # 封装 Velocity
        vel_msg = Twist()
        speed = 3.6 * math.sqrt(velocity.x**2 + velocity.y**2)
        vel_msg.linear.x = speed # km/h

        self.pose_pub.publish(pose_msg)
        self.vel_pub.publish(vel_msg)

def main(args=None):
    rclpy.init(args=args)
    node = LocalizationNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
