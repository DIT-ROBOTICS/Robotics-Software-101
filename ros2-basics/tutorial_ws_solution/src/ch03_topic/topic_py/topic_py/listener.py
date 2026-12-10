# 第 3 章：Topic，listener（接收端）
# 目標：訂閱 'test_topic'，每收到一則 message 就印出 "I heard: ..."。
#
#   subscription：node 用來收 message 的物件。建立時給它一個 callback，
#                 每收到一則 message，spin 就會呼叫這個 callback，並把 message 傳進去。
#
# 這個 node 沒有 timer：它什麼時候做事，完全看 message 什麼時候到。
# spin 除了處理 timer，也負責處理「收到 message」這件事。

import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class Listener(Node):
    def __init__(self):
        super().__init__('listener')

        self.subscription = self.create_subscription(String, 'test_topic', self.on_message, 10)

    # 每收到一則 message，spin 就呼叫一次這個函式，msg 就是收到的 message
    def on_message(self, msg):
        self.get_logger().info(f'I heard: {msg.data}')


def main():
    rclpy.init()
    node = Listener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
