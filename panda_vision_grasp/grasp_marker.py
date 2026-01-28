#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PointStamped
from visualization_msgs.msg import Marker

class GraspMarker(Node):
    def __init__(self):
        super().__init__("grasp_marker")
        self.marker_pub = self.create_publisher(Marker, "/grasp_marker", 10)
        self.create_subscription(PointStamped, "/grasp_point_camera", self.point_cb, 10)
        self.get_logger().info("Listening to /grasp_point_camera and publishing /grasp_marker")

    def point_cb(self, msg: PointStamped):
        m = Marker()
        m.header = msg.header
        m.ns = "grasp"
        m.id = 0
        m.type = Marker.SPHERE
        m.action = Marker.ADD
        m.pose.position.x = msg.point.x
        m.pose.position.y = msg.point.y
        m.pose.position.z = msg.point.z
        m.pose.orientation.w = 1.0
        m.scale.x = 0.2
        m.scale.y = 0.2
        m.scale.z = 0.2
        m.color.r = 1.0
        m.color.g = 0.2
        m.color.b = 0.8
        m.color.a = 1.0
        self.marker_pub.publish(m)

def main():
    rclpy.init()
    node = GraspMarker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.shutdown()

if __name__ == "__main__":
    main()
