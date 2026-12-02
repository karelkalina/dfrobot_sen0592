#!/usr/bin/env python3
import math
import requests
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range

class SEN0592Node(Node):
    def __init__(self):
        super().__init__('sen0592_node')
        self.declare_parameter('sensor_ip', '192.168.105.70')
        self.declare_parameter('frame_id', 'sen0592_link')
        self.declare_parameter('poll_period', 0.1)

        self.sensor_ip = self.get_parameter('sensor_ip').get_parameter_value().string_value
        self.frame_id = self.get_parameter('frame_id').get_parameter_value().string_value
        poll_period = self.get_parameter('poll_period').get_parameter_value().double_value

        self.url = f'http://{self.sensor_ip}/sensor/distance'
        self.session = requests.Session()
        self.publisher_ = self.create_publisher(Range, '/sen0592/range', 10)
        self.timer = self.create_timer(poll_period, self.timer_callback)

        self.get_logger().info(f'SEN0592 node started: {self.url}')

    def timer_callback(self):
        try:
            response = self.session.get(self.url, timeout=(1.0, 2.0))
            response.raise_for_status()
            data = response.json()
            value = data.get('value')
            if value is None:
                return
            distance_mm = float(value)
            distance_m = distance_mm / 1000.0
            if not math.isfinite(distance_m) or distance_mm >= 65535.0 or distance_m < 0.03 or distance_m > 5.0:
                return

            msg = Range()
            msg.header.stamp = self.get_clock().now().to_msg()
            msg.header.frame_id = self.frame_id
            msg.radiation_type = Range.ULTRASOUND
            msg.field_of_view = 1.396  # ~80 deg
            msg.min_range = 0.03
            msg.max_range = 5.0
            msg.range = distance_m

            self.publisher_.publish(msg)
        except Exception as e:
            self.get_logger().warn(f'Error: {e}', throttle_duration_sec=2.0)

def main(args=None):
    rclpy.init(args=args)
    node = SEN0592Node()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.session.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()

if __name__ == '__main__':
    main()
