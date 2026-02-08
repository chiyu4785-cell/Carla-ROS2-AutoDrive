import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray, Float32

class DecisionNode(Node):
    def __init__(self):
        super().__init__('decision_node')
        # 订阅感知数据
        self.sub = self.create_subscription(Float32MultiArray, '/perception/obstacles', self.percept_cb, 10)
        # 发布目标速度 (km/h)
        self.speed_pub = self.create_publisher(Float32, '/decision/target_speed', 10)
        
        self.default_speed = 25.0

    def percept_cb(self, msg):
        # 拿到感知特征
        bottom_y, area_pct, center_x = msg.data
        target_speed_msg = Float32()

        # 运用你的避障逻辑：如果物体在本车道且很近
        if 0.25 < center_x < 0.75:
            if bottom_y > 0.82 or area_pct > 0.15:
                target_speed_msg.data = 0.0  # 决策：必须停车
            elif bottom_y > 0.65:
                target_speed_msg.data = 10.0 # 决策：减速慢行
            else:
                target_speed_msg.data = self.default_speed
        else:
            target_speed_msg.data = self.default_speed
        
        self.speed_pub.publish(target_speed_msg)

def main():
    rclpy.init()
    rclpy.spin(DecisionNode())
