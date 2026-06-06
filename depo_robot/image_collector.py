import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
import numpy as np
import cv2
import os
import time

class ImageCollector(Node):
    def __init__(self):
        super().__init__('image_collector')
        self.subscription = self.create_subscription(
            Image,
            '/camera/image_raw',
            self.image_callback,
            10)
        self.save_dir = os.path.expanduser('~/depo_dataset/images')
        os.makedirs(self.save_dir, exist_ok=True)
        self.count = 0
        self.last_save = time.time()
        self.get_logger().info(f'Goruntu kaydediliyor: {self.save_dir}')

    def imgmsg_to_cv2(self, msg):
        return np.frombuffer(msg.data, dtype=np.uint8).reshape(
            msg.height, msg.width, -1)

    def image_callback(self, msg):
        # Her 2 saniyede bir kaydet
        if time.time() - self.last_save < 2.0:
            return
        frame = self.imgmsg_to_cv2(msg)
        filename = os.path.join(self.save_dir, f'frame_{self.count:04d}.jpg')
        cv2.imwrite(filename, frame)
        self.count += 1
        self.last_save = time.time()
        self.get_logger().info(f'Kaydedildi: {filename}')

def main(args=None):
    rclpy.init(args=args)
    node = ImageCollector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
