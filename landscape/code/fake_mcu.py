# Stands in for the firmware on the microcontroller: it drives the wheels at the last speed it
# was asked for on /cmd_vel. With the watchdog on (the default), it stops the wheels when
# /cmd_vel has been silent for 0.2 s, and reports it on /mcu/status.
#   python3 fake_mcu.py      watchdog on
#   python3 fake_mcu.py off  watchdog off: the last command stays in force
import sys
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from geometry_msgs.msg import Twist
from std_msgs.msg import String

TIMEOUT = 0.2   # s


class FakeMcu(Node):
    def __init__(self, watchdog):
        super().__init__('fake_mcu')
        self.watchdog = watchdog
        self.speed = 0.0                 # what the wheels are doing (m/s)
        self.last_cmd = None
        self.stopped = False
        self.status = self.create_publisher(String, 'mcu/status', 10)
        self.create_subscription(Twist, 'cmd_vel', self.on_cmd, 10)
        self.create_timer(0.01, self.loop)          # the firmware's loop, 100 times a second
        self.create_timer(0.5, self.show)
        self.say(f'watchdog {"on, " + str(TIMEOUT) + " s" if watchdog else "OFF"}')

    def now(self):
        return self.get_clock().now().nanoseconds / 1e9

    def say(self, text):
        self.get_logger().info(text)
        self.status.publish(String(data=text))

    def on_cmd(self, msg):
        self.last_cmd = self.now()
        self.speed = msg.linear.x
        if self.stopped:
            self.stopped = False
            self.say('cmd_vel back: driving again')

    def loop(self):
        if not self.watchdog or self.last_cmd is None or self.stopped:
            return
        silent = self.now() - self.last_cmd
        if silent > TIMEOUT:
            self.speed = 0.0
            self.stopped = True
            self.say(f'WATCHDOG: no cmd_vel for {silent:.2f} s, wheels stopped')

    def show(self):
        self.get_logger().info(f'wheels: {self.speed:.2f} m/s')


def main():
    rclpy.init()
    try:
        rclpy.spin(FakeMcu(watchdog=sys.argv[1:] != ['off']))
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
