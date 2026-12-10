# talker: publishes "hello N" on /chatter, once a second.
#   python3 talker.py               reliable (the default)
#   python3 talker.py best_effort   like a sensor driver: no resending
import sys
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy
from std_msgs.msg import String


class Talker(Node):
    def __init__(self, qos):
        super().__init__('talker')
        self.pub = self.create_publisher(String, 'chatter', qos)
        self.n = 0
        self.create_timer(1.0, self.tick)

    def tick(self):
        self.n += 1
        msg = String(data=f'hello {self.n}')
        self.pub.publish(msg)
        self.get_logger().info(f'sent: {msg.data}')


qos = QoSProfile(depth=10)
if 'best_effort' in sys.argv:
    qos.reliability = ReliabilityPolicy.BEST_EFFORT
rclpy.init()
rclpy.spin(Talker(qos))
