# map_pub: publishes the map once, at start-up, like a map server. Then it just stays alive.
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, DurabilityPolicy
from std_msgs.msg import String

rclpy.init()
node = Node('map_pub')
qos = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
pub = node.create_publisher(String, 'map', qos)
pub.publish(String(data='map v1: 3 x 2 m field'))
node.get_logger().info('map published, once')
rclpy.spin(node)
