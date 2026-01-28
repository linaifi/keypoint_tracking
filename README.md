# panda_vision_grasp (ROS 2 Jazzy)

Vision-to-grasp demo pipeline for a Franka Panda using:
- OpenCV SIFT + homography (2D grasp pixel)
- Depth image + camera intrinsics (pixel -> 3D point in camera frame)
- TF transform (camera frame -> panda_link0)
- RViz marker visualization (/grasp_marker)
- MoveIt (fake hardware) to move the Panda toward the grasp point

## What you see in RViz
- Franka Panda robot (MoveIt demo / fake hardware)
- A purple sphere marker at the computed grasp point

## Topics (main)
Input:
- `/camera/color/camera_info` (CameraInfo)
- `/camera/depth/image_raw/compressed` (CompressedImage, 16UC1 PNG depth)
- `/camera/color/image_raw/compressed` (CompressedImage)  *(used by SIFT)*
Output:
- `/grasp_pixel` (geometry_msgs/PointStamped)
- `/grasp_point_camera` (geometry_msgs/PointStamped)
- `/grasp_point_base` (geometry_msgs/PointStamped, in `panda_link0`)
- `/grasp_marker` (visualization_msgs/Marker)

## Quick start (one command)
### 0) Requirements
- Ubuntu + ROS 2 Jazzy installed
- MoveIt demo packages installed:
  - `moveit_resources_panda_moveit_config`
  - `moveit_resources_panda_description`

### 1) Run
From this repo folder:
```bash
cd ~/panda_ws/src/panda_vision_grasp
./run_demo.sh
