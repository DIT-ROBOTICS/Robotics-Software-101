# A fake detector: 50 ms of work per image, so at most 20 images a second.
# It copies the image's stamp into its result: the result is about that moment.
#   python3 detector.py 10   subscription queue of 10 (rclpy's usual choice)
#   python3 detector.py 1    keep only the newest image
import sys
import time
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from rclpy.qos import QoSProfile
from sensor_msgs.msg import Image
from geometry_msgs.msg import PointStamped

WORK = 0.050   # s per image


class Detector(Node):
    def __init__(self, depth):
        super().__init__('detector')
        self.pub = self.create_publisher(PointStamped, 'detections', 10)
        self.create_subscription(Image, 'image', self.on_image, QoSProfile(depth=depth))
        self.get_logger().info(f'queue depth {depth}')

    def on_image(self, img):
        end = time.monotonic() + WORK          # stands in for running a network on the image
        while time.monotonic() < end:
            pass
        out = PointStamped()
        out.header = img.header                # same stamp: when the picture was taken
        out.point.x = 1.0
        self.pub.publish(out)


def main():
    rclpy.init()
    try:
        rclpy.spin(Detector(int(sys.argv[1]) if len(sys.argv) > 1 else 10))
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
