import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from nav_msgs.msg import Odometry
from std_msgs.msg import String
from flask import Flask, Response, render_template_string
from flask_socketio import SocketIO
import numpy as np
import cv2
import threading
import json

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins='*')

latest_frame = None
detections = []
robot_pos = {'x': 0.0, 'y': 0.0}

HTML = '''
<!DOCTYPE html>
<html>
<head>
  <title>Depo Robot Dashboard</title>
  <script src="https://cdnjs.cloudflare.com/ajax/libs/socket.io/4.0.1/socket.io.js"></script>
  <style>
    body { background:#1a1a2e; color:#eee; font-family:Arial; margin:0; padding:20px; }
    h1 { color:#00d4ff; text-align:center; }
    .grid { display:grid; grid-template-columns:2fr 1fr; gap:20px; margin-top:20px; }
    .card { background:#16213e; border-radius:10px; padding:15px; }
    .card h3 { color:#00d4ff; margin-top:0; }
    img { width:100%; border-radius:8px; }
    .detection { background:#0f3460; margin:5px 0; padding:8px; border-radius:5px; }
    .conf { color:#00d4ff; font-weight:bold; }
    .pos { font-size:1.2em; color:#00d4ff; }
    .status { display:inline-block; width:10px; height:10px;
              border-radius:50%; background:#00ff88; margin-right:8px; }
  </style>
</head>
<body>
  <h1>🤖 Depo Robot Dashboard</h1>
  <div class="grid">
    <div class="card">
      <h3><span class="status"></span>Canlı Kamera — YOLOv8</h3>
      <img id="camera" src="/video_feed" />
    </div>
    <div class="card">
      <h3>📍 Robot Konumu</h3>
      <p class="pos">X: <span id="pos_x">0.00</span> m</p>
      <p class="pos">Y: <span id="pos_y">0.00</span> m</p>
      <h3>🎯 Son Tespitler</h3>
      <div id="detections"></div>
    </div>
  </div>
  <script>
    var socket = io();
    socket.on('detection', function(data) {
      document.getElementById('pos_x').textContent = data.x.toFixed(2);
      document.getElementById('pos_y').textContent = data.y.toFixed(2);
      var html = '';
      data.detections.forEach(function(d) {
        html += '<div class="detection">' + d.name +
                ' <span class="conf">' + (d.conf*100).toFixed(0) + '%</span></div>';
      });
      document.getElementById('detections').innerHTML = html;
    });
  </script>
</body>
</html>
'''

class DashboardNode(Node):
    def __init__(self):
        super().__init__('dashboard_node')
        self.subscription_img = self.create_subscription(
            Image, '/yolo/image', self.image_callback, 10)
        self.subscription_odom = self.create_subscription(
            Odometry, '/odom', self.odom_callback, 10)
        self.get_logger().info('Dashboard Node baslatildi')

    def imgmsg_to_cv2(self, msg):
        return np.frombuffer(msg.data, dtype=np.uint8).reshape(
            msg.height, msg.width, -1)

    def image_callback(self, msg):
        global latest_frame
        frame = self.imgmsg_to_cv2(msg)
        latest_frame = frame

    def odom_callback(self, msg):
        global robot_pos
        robot_pos['x'] = msg.pose.pose.position.x
        robot_pos['y'] = msg.pose.pose.position.y
        socketio.emit('detection', {
            'x': robot_pos['x'],
            'y': robot_pos['y'],
            'detections': detections
        })

def generate_frames():
    while True:
        if latest_frame is not None:
            _, buffer = cv2.imencode('.jpg', latest_frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' +
                   frame_bytes + b'\r\n')

@app.route('/')
def index():
    return render_template_string(HTML)

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

def ros_spin(node):
    rclpy.spin(node)

def main(args=None):
    rclpy.init(args=args)
    node = DashboardNode()
    ros_thread = threading.Thread(target=ros_spin, args=(node,), daemon=True)
    ros_thread.start()
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)

if __name__ == '__main__':
    main()
