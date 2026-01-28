#!/usr/bin/env python3
"""
move_to_grasp_pymoveit2.py

Robust grasp demo for Panda using:
- /grasp_point_base (PointStamped in panda_link0)
- MoveIt via pymoveit2
- Gripper action via /panda_hand_controller/gripper_cmd

Key fix:
- We DO NOT depend on pymoveit2 internal "joint_state" storage.
- We subscribe to /joint_states ourselves and wait until Panda joints appear.
"""

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.action import ActionClient

from geometry_msgs.msg import PointStamped
from sensor_msgs.msg import JointState
from control_msgs.action import GripperCommand

from pymoveit2 import MoveIt2


class MoveToGrasp(Node):
    def __init__(self):
        super().__init__("move_to_grasp_pymoveit2")

        # ---- Frames ----
        self.base_frame = "panda_link0"
        self.ee_frame = "panda_hand"

        # ---- Offsets (m) ----
        self.pre_offset = 0.10
        self.grasp_offset = 0.02
        self.retreat_offset = 0.15

        # ---- Timing between steps (seconds, sim time) ----
        self.wait_between_steps = 3.0  # increase to 4-5 if needed

        # ---- Internal state ----
        self.target_point = None
        self.stage = 0
        self.last_action_time = None

        # Joint states readiness (we track it ourselves)
        self.joint_state_ready = False
        self.last_joint_state = None

        # ---- MoveIt ----
        self.moveit2 = MoveIt2(
            node=self,
            joint_names=[
                "panda_joint1", "panda_joint2", "panda_joint3",
                "panda_joint4", "panda_joint5", "panda_joint6", "panda_joint7"
            ],
            base_link_name=self.base_frame,
            end_effector_name=self.ee_frame,
            group_name="panda_arm",
        )
        self.moveit2.max_velocity = 0.2
        self.moveit2.max_acceleration = 0.2

        # ---- Gripper ----
        self.gripper = ActionClient(self, GripperCommand, "/panda_hand_controller/gripper_cmd")

        # ---- Subscribers ----
        self.create_subscription(
            JointState,
            "/joint_states",
            self.cb_joint_states,
            qos_profile_sensor_data
        )

        self.create_subscription(
            PointStamped,
            "/grasp_point_base",
            self.cb_grasp_point,
            qos_profile_sensor_data
        )

        # ---- Timer drives state machine ----
        self.timer = self.create_timer(0.2, self.step)

        self.get_logger().info("Waiting for /grasp_point_base ...")

    # -------------------------
    # Joint states callback
    # -------------------------
    def cb_joint_states(self, msg: JointState):
        self.last_joint_state = msg

        # Mark ready only once we see Panda arm joints
        names = set(msg.name)
        if "panda_joint1" in names and "panda_joint7" in names:
            if not self.joint_state_ready:
                self.get_logger().info("Joint states are ready ✅ (/joint_states contains panda joints)")
            self.joint_state_ready = True

    # -------------------------
    # Grasp point callback (one-shot)
    # -------------------------
    def cb_grasp_point(self, msg: PointStamped):
        if self.target_point is not None:
            return

        if msg.header.frame_id != self.base_frame:
            self.get_logger().warn(f"Ignoring grasp point in frame '{msg.header.frame_id}' (need '{self.base_frame}')")
            return

        self.target_point = msg.point
        self.stage = 0
        self.last_action_time = self.get_clock().now()

        self.get_logger().info(
            f"Target received: x={msg.point.x:.3f}, y={msg.point.y:.3f}, z={msg.point.z:.3f}"
        )

    # -------------------------
    # Non-blocking gripper (fire-and-forget)
    # -------------------------
    def command_gripper(self, width: float, effort: float = 40.0):
        if not self.gripper.wait_for_server(timeout_sec=0.5):
            self.get_logger().warn("Gripper server not ready (skipping gripper command)")
            return

        goal = GripperCommand.Goal()
        goal.command.position = float(width)
        goal.command.max_effort = float(effort)
        self.gripper.send_goal_async(goal)

    # -------------------------
    # State machine
    # -------------------------
    def step(self):
        # Need a target first
        if self.target_point is None:
            return

        # Need joint states ready before any MoveIt motion
        if not self.joint_state_ready:
            # print occasionally without spamming
            return

        now = self.get_clock().now()
        elapsed = (now - self.last_action_time).nanoseconds * 1e-9

        # Space out steps
        if elapsed < self.wait_between_steps:
            return

        self.last_action_time = now

        x = float(self.target_point.x)
        y = float(self.target_point.y)
        z = float(self.target_point.z)

        quat_xyzw = [0.0, 1.0, 0.0, 0.0]

        if self.stage == 0:
            self.get_logger().info("Step 0: Open gripper")
            self.command_gripper(0.08)
            self.stage += 1
            return

        if self.stage == 1:
            self.get_logger().info("Step 1: Pre-grasp")
            self.moveit2.move_to_pose(position=[x, y, z + self.pre_offset], quat_xyzw=quat_xyzw)
            self.stage += 1
            return

        if self.stage == 2:
            self.get_logger().info("Step 2: Descend")
            self.moveit2.move_to_pose(position=[x, y, z + self.grasp_offset], quat_xyzw=quat_xyzw)
            self.stage += 1
            return

        if self.stage == 3:
            self.get_logger().info("Step 3: Close gripper")
            self.command_gripper(0.0)
            self.stage += 1
            return

        if self.stage == 4:
            self.get_logger().info("Step 4: Retreat")
            self.moveit2.move_to_pose(position=[x, y, z + self.retreat_offset], quat_xyzw=quat_xyzw)
            self.stage += 1
            return

        if self.stage == 5:
            self.get_logger().info("Grasp sequence finished 🎉")
            self.timer.cancel()
            return


def main():
    rclpy.init()
    node = MoveToGrasp()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == "__main__":
    main()

