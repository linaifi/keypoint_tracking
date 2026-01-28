#!/usr/bin/env python3
import rclpy
from rclpy.node import Node

from sensor_msgs.msg import CameraInfo, CompressedImage
from geometry_msgs.msg import PointStamped

import numpy as np
import cv2


class PixelTo3D(Node):
    def __init__(self):
        super().__init__("pixel_to_3d")

        # Default pixel (used until /grasp_pixel arrives)
        self.u = 640
        self.v = 360

        # Camera intrinsics
        self.fx = None
        self.fy = None
        self.cx = None
        self.cy = None
        self.have_intrinsics = False
        self.logged_intrinsics = False

        # Publisher: 3D grasp point in camera frame
        self.point_pub = self.create_publisher(
            PointStamped,
            "/grasp_point_camera",
            10
        )

        # Subscriptions
        self.create_subscription(
            CameraInfo,
            "/camera/color/camera_info",
            self.camera_info_cb,
            10
        )

        self.create_subscription(
            CompressedImage,
            "/camera/depth/image_raw/compressed",
            self.depth_cb,
            10
        )

        self.create_subscription(
            PointStamped,
            "/grasp_pixel",
            self.grasp_pixel_cb,
            10
        )

        self.get_logger().info(
            "Waiting for camera_info, depth image, and grasp pixel..."
        )

    def grasp_pixel_cb(self, msg: PointStamped):
        self.u = int(round(msg.point.x))
        self.v = int(round(msg.point.y))
        self.get_logger().info(
            f"Updated grasp pixel to (u={self.u}, v={self.v})"
        )

    def camera_info_cb(self, msg: CameraInfo):
        self.fx = float(msg.k[0])
        self.fy = float(msg.k[4])
        self.cx = float(msg.k[2])
        self.cy = float(msg.k[5])
        self.have_intrinsics = True

        if not self.logged_intrinsics:
            self.get_logger().info(
                f"Got intrinsics: fx={self.fx:.3f}, fy={self.fy:.3f}, "
                f"cx={self.cx:.3f}, cy={self.cy:.3f}"
            )
            self.logged_intrinsics = True

    def depth_cb(self, msg: CompressedImage):
        if not self.have_intrinsics:
            return

        # Decode PNG-compressed 16UC1 depth image
        np_arr = np.frombuffer(msg.data, dtype=np.uint8)
        depth_img = cv2.imdecode(np_arr, cv2.IMREAD_UNCHANGED)

        if depth_img is None or depth_img.ndim != 2:
            self.get_logger().error("Invalid depth image.")
            return

        h, w = depth_img.shape
        if not (0 <= self.u < w and 0 <= self.v < h):
            self.get_logger().error(
                f"Pixel (u={self.u}, v={self.v}) out of bounds ({w}x{h})"
            )
            return

        z_mm = int(depth_img[self.v, self.u])
        if z_mm == 0:
            self.get_logger().warn(
                f"Depth is zero at (u={self.u}, v={self.v})"
            )
            return

        z = z_mm / 1000.0  # mm → meters
        x = (self.u - self.cx) * z / self.fx
        y = (self.v - self.cy) * z / self.fy

        pt = PointStamped()
        pt.header = msg.header
        pt.point.x = x
        pt.point.y = y
        pt.point.z = z

        self.point_pub.publish(pt)

        self.get_logger().info(
            f"Pixel (u={self.u}, v={self.v}) depth={z_mm} mm → "
            f"X={x:.3f}, Y={y:.3f}, Z={z:.3f} (m)"
        )


def main():
    rclpy.init()
    node = PixelTo3D()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()
