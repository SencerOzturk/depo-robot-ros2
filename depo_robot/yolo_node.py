import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from ultralytics import YOLO
import numpy as np
import cv2

class YoloNode(Node):
    def __init__(self):
        super().__init__('yolo_node')
        self.model = YOLO('/home/sencer/depo_dataset/runs/depo_model/weights/best.pt')
        self.subscription = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.publisher = self.create_publisher(Image, '/yolo/image', 10)
        self.get_logger().info('Depo YOLOv8 Node baslatildi')

    def imgmsg_to_cv2(self, msg):
        frame = np.frombuffer(msg.data, dtype=np.uint8).reshape(
            msg.height, msg.width, -1)
        # RGB → BGR düzeltmesi
        return cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

    def cv2_to_imgmsg(self, frame, msg):
        out = Image()
        out.header = msg.header
        out.height = frame.shape[0]
        out.width = frame.shape[1]
        out.encoding = 'bgr8'
        out.step = frame.shape[1] * 3
        out.data = frame.tobytes()
        return out

    def image_callback(self, msg):
        frame = self.imgmsg_to_cv2(msg)
        results = self.model(frame, verbose=False)
        annotated = results[0].plot()
        for box in results[0].boxes:
            cls = self.model.names[int(box.cls)]
            conf = float(box.conf)
            self.get_logger().info(f'Tespit: {cls} - {conf:.2f}')
        out_msg = self.cv2_to_imgmsg(annotated, msg)
        self.publisher.publish(out_msg)

def main(args=None):
    rclpy.init(args=args)
    node = YoloNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
