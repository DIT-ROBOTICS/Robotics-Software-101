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

        # TODO 1：建立 publisher，型別 String，topic 名稱 'test_topic'，佇列長度 10。
        #   self.publisher = self.create_publisher(型別, 'topic 名稱', 佇列長度)
        #   佇列長度：網路來不及送時，最多先存幾則，超過就丟掉最舊的。

        self.create_timer(0.5, self.on_timer)  # 第 1 章的 timer

    def on_timer(self):
        self.count += 1
        # TODO 2：建立一則 message，填好內容，再 publish 出去。
        #   msg = String()
        #   msg.data = f'hello {self.count}'
        #   self.publisher.publish(msg)
        #   最後用 self.get_logger().info(...) 印出送了什麼。


def main():
    rclpy.init()
    node = Talker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
