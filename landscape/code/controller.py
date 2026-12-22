# The user of the detections. Once a second it prints how many arrived and how old they were:
# age = now - header.stamp = time since the picture was taken.
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from rclpy.time import Time
from geometry_msgs.msg import PointStamped


class Controller(Node):
    def __init__(self):
        super().__init__('controller')
        self.ages = []
        self.create_subscription(PointStamped, 'detections', self.on_detection, 10)
        self.create_timer(1.0, self.report)

    def on_detection(self, d):
        age = self.get_clock().now() - Time.from_msg(d.header.stamp)
        self.ages.append(age.nanoseconds / 1e6)        # ms

    def report(self):
        a, self.ages = self.ages, []
        if a:
            self.get_logger().info(f'{len(a):2d} detections/s   age: min {min(a):4.0f} ms   '
                                   f'avg {sum(a) / len(a):4.0f} ms   max {max(a):4.0f} ms')


def main():
    rclpy.init()
    try:
        rclpy.spin(Controller())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
