#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import CompressedImage
from geometry_msgs.msg import PointStamped

import numpy as np
import cv2


class SiftToGraspPixel(Node):
    def __init__(self):
        super().__init__('sift_to_grasp_pixel')

        # Only declare if not already declared
        if not self.has_parameter('use_sim_time'):
            self.declare_parameter('use_sim_time', True)

        self.pub = self.create_publisher(
            PointStamped,
            '/grasp_pixel',
            10
        )

        self.sub = self.create_subscription(
            CompressedImage,
            '/camera/color/image_raw/compressed',
            self.cb_image,
            qos_profile_sensor_data
        )

        self.get_logger().info("SIFT->/grasp_pixel node started. Waiting for images...")


        # TODO: initialize your SIFT/template stuff here (load template, precompute keypoints, etc.)
        # Example:
        # self.sift = cv2.SIFT_create()
        # self.template = cv2.imread('/path/to/template.png', cv2.IMREAD_GRAYSCALE)
        # self.kp_t, self.des_t = self.sift.detectAndCompute(self.template, None)

    def cb_image(self, msg: CompressedImage):
        # Decode compressed image to OpenCV BGR
        np_arr = np.frombuffer(msg.data, np.uint8)
        bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if bgr is None:
            self.get_logger().warn("Failed to decode compressed image")
            return

        # ---- YOUR SIFT + HOMOGRAPHY CODE GOES HERE ----
        # You must return a tuple (u, v) pixel coordinates, or None if not found.
        uv = self.compute_grasp_pixel(bgr)

        if uv is None:
            return

        u, v = uv

        # Publish PointStamped with u,v in x,y
        out = PointStamped()
        out.header.stamp = msg.header.stamp
        out.header.frame_id = 'camera_color_optical_frame'
        out.point.x = float(u)
        out.point.y = float(v)
        out.point.z = 0.0
        self.pub.publish(out)

        self.get_logger().info(f"Published /grasp_pixel: u={u:.1f}, v={v:.1f}")

    def compute_grasp_pixel(self, bgr_image):
        """
        Replace this function with your real SIFT + homography.
        Return (u, v) in pixel coordinates, or None if detection fails.
        """

        # TEMP: publish the center of the image as a sanity check
        h, w = bgr_image.shape[:2]
        return (w * 0.5, h * 0.5)


def main(args=None):
    rclpy.init(args=args)
    node = SiftToGraspPixel()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

