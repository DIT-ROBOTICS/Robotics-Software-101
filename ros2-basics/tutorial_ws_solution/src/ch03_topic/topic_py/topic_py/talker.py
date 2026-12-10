# 第 3 章：Topic，talker（發送端）
# 目標：每 0.5 秒在 topic "test_topic" 上送出一則 "hello N"。
#
#   topic    ：一個有名字的頻道。publisher 往裡面送 message，
#              每個訂閱（subscribe）同名 topic 的 node 都會收到。
#   message  ：topic 上傳的資料，型別是固定的。這裡用 std_msgs/msg/String，
#              它只有一個欄位 data（字串）。用 `ros2 interface show std_msgs/msg/String` 看。
#   publisher：node 用來送 message 的物件。
#
# node、timer、spin 的寫法和第 1 章一樣。

import rclpy
from rclpy.node import Node
from std_msgs.msg import String  # message 型別：std_msgs/msg/String

class Talker(Node):
    def __init__(self):
        super().__init__('talker')
        self.count = 0

        self.publisher = self.create_publisher(String, 'test_topic', 10)

        self.create_timer(0.5, self.on_timer)  # 第 1 章的 timer

    def on_timer(self):
        self.count += 1
        msg = String()
        msg.data = f'hello {self.count}'
        self.publisher.publish(msg)
        self.get_logger().info(f'sent: {msg.data}')

def main():
    rclpy.init()
    node = Talker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
