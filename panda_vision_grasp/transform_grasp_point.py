#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from geometry_msgs.msg import PointStamped

import tf2_ros
from tf2_geometry_msgs import do_transform_point


class GraspPointTransformer(Node):
    def __init__(self):
        super().__init__('grasp_point_transformer')

        # TF2
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        self.target_frame = 'panda_link0'

        # Sub / pub
        self.sub = self.create_subscription(
            PointStamped,
            '/grasp_point_camera',
            self.cb_point,
            qos_profile_sensor_data
        )
        self.pub = self.create_publisher(PointStamped, '/grasp_point_base', 10)

        self.get_logger().info("Running: /grasp_point_camera -> /grasp_point_base (panda_link0)")

    def cb_point(self, msg: PointStamped):
        source_frame = msg.header.frame_id

        # IMPORTANT: use latest transform (avoids rosbag /clock timestamp issues)
        try:
            tf = self.tf_buffer.lookup_transform(
                self.target_frame,
                source_frame,
                rclpy.time.Time(),  # latest
                timeout=rclpy.duration.Duration(seconds=0.5)
            )
        except Exception as e:
            self.get_logger().warn(f"TF lookup failed {source_frame} -> {self.target_frame}: {e}")
            return

        out = do_transform_point(msg, tf)
        out.header.frame_id = self.target_frame
        self.pub.publish(out)


def main(args=None):
    rclpy.init(args=args)
    node = GraspPointTransformer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

