# 第 1 章：第一個 node（Python 版，概念和 C++ 版完全一樣）
# 目標：寫一個每秒印一次 "hello 1"、"hello 2"……的 node。
#
# 先認識三個名詞：
#   node  ：ROS 2 程式的基本單位。每個 node 都有名字，跑起來後用 `ros2 node list` 看得到。
#   timer ：每隔固定時間，呼叫一次你指定的函式。這種「事情發生時才被呼叫」的函式叫 callback。
#   spin  ：讓 node 開始等事情發生（時間到、收到訊息……），發生了就呼叫對應的 callback。
#           沒有 spin，callback 永遠不會被呼叫。

import rclpy
from rclpy.node import Node


# 自己的 node 就是一個繼承 Node 的 class
class Hello(Node):
    def __init__(self):
        super().__init__('hello')  # node 的名字，ros2 node list 會看到 /hello
        self.get_logger().info('node started')  # 這個 node 的 logger，用來印訊息
        self.count = 0

        # TODO 1：建立一個每 1 秒觸發一次的 timer，時間到就呼叫 self.on_timer。
        #   self.create_timer(週期（秒）, callback)
        #   - callback 直接寫函式名稱 self.on_timer，不要加括號（加了就變成「現在馬上呼叫」）

    # timer 每觸發一次，就會呼叫這個函式
    def on_timer(self):
        # TODO 2：self.count 加 1，然後印出 "hello N"（N 是 self.count）。
        #   self.get_logger().info(f'hello {self.count}')
        pass


def main():
    rclpy.init()           # 1. 初始化 ROS 2，每個 node 程式都要先做
    node = Hello()         # 2. 建立 node（會執行上面的 __init__）
    try:
        rclpy.spin(node)   # 3. 開始等事情發生、呼叫 callback，直到按 Ctrl+C
    except KeyboardInterrupt:
        pass               # 按 Ctrl+C 會跳到這裡，正常結束
    node.destroy_node()    # 4. 收尾
    rclpy.try_shutdown()
