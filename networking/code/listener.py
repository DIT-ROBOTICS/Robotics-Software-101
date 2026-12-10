# listener: prints every message that arrives on a topic (/chatter by default).
#   python3 listener.py                         reliable, volatile (the defaults)
#   python3 listener.py map transient_local     /map, and ask for what was sent before we started
import sys
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from std_msgs.msg import String


class Listener(Node):
    def __init__(self, topic, qos):
        super().__init__('listener')
        self.create_subscription(String, topic, self.on_msg, qos)

    def on_msg(self, msg):
        self.get_logger().info(f'got: {msg.data}')


args = sys.argv[1:]
qos = QoSProfile(depth=10)
if 'transient_local' in args:
    qos.durability = DurabilityPolicy.TRANSIENT_LOCAL
    args.remove('transient_local')
topic = args[0] if args else 'chatter'
rclpy.init()
rclpy.spin(Listener(topic, qos))
