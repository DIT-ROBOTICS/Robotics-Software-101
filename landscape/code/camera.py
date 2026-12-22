# A fake camera: 30 frames a second. Each frame's header.stamp is the moment it was taken.
import rclpy
from rclpy.node import Node
from rclpy.executors import ExternalShutdownException
from sensor_msgs.msg import Image


class Camera(Node):
    def __init__(self):
        super().__init__('camera')
        self.pub = self.create_publisher(Image, 'image', 10)
        self.create_timer(1 / 30, self.shoot)

    def shoot(self):
        img = Image(height=48, width=64, encoding='mono8', step=64, data=bytes(64 * 48))
        img.header.stamp = self.get_clock().now().to_msg()    # when the picture was taken
        img.header.frame_id = 'camera'
        self.pub.publish(img)


def main():
    rclpy.init()
    try:
        rclpy.spin(Camera())
    except (KeyboardInterrupt, ExternalShutdownException):
        pass


if __name__ == '__main__':
    main()
