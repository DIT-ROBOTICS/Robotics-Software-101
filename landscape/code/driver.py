# Stands in for nav's controller: asks for 0.5 m/s forward, 20 times a second, on /cmd_vel.
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from geometry_msgs.msg import Twist


class Driver(Node):
    def __init__(self):
        super().__init__('driver')
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_timer(0.05, self.tick)

    def tick(self):
        cmd = Twist()
        cmd.linear.x = 0.5
        self.pub.publish(cmd)


def main():
    rclpy.init()
    try:
        rclpy.spin(Driver())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
