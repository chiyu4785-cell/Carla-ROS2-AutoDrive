import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import Float32
import carla, math, numpy as np

class PlanningNode(Node):
    def __init__(self):
        super().__init__('planning_node')
        # 订阅决策的目标速度
        self.create_subscription(Float32, '/decision/target_speed', self.speed_cb, 10)
        # 订阅定位数据
        self.create_subscription(PoseStamped, '/ego_vehicle/pose', self.pose_cb, 10)
        
        self.target_speed = 0.0
        self.wheelbase = 2.9
        self.lookahead = 5.0

        # 连接 CARLA 执行控制
        self.client = carla.Client('localhost', 2000)
        self.world = self.client.get_world()
        self.vehicle = None # 启动时需匹配到你的特斯拉

    def speed_cb(self, msg):
        self.target_speed = msg.data

    def pose_cb(self, msg):
        if self.vehicle is None: 
            # 简化的匹配逻辑
            actors = self.world.get_actors().filter('vehicle.tesla.*')
            if actors: self.vehicle = actors[0]
            return

        # 1. Pure Pursuit 计算转向 (Steer)
        # 这里运用你原有的计算公式，根据 msg.pose 计算 ly
        # steer = math.atan2(2.0 * self.wheelbase * ly, self.lookahead**2)
        
        # 2. 速度规划
        v = self.vehicle.get_velocity()
        current_speed = 3.6 * math.sqrt(v.x**2 + v.y**2)
        
        control = carla.VehicleControl()
        control.steer = float(np.clip(steer, -1.0, 1.0))
        
        # 3. 这里的逻辑就是执行决策命令
        if self.target_speed == 0.0:
            control.throttle = 0.0
            control.brake = 1.0
        else:
            control.throttle = 0.4 if current_speed < self.target_speed else 0.0
            control.brake = 0.0
            
        self.vehicle.apply_control(control)

def main():
    rclpy.init()
    rclpy.spin(PlanningNode())
