from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    bag_path = LaunchConfiguration("bag_path")
    use_sim_time = LaunchConfiguration("use_sim_time")

    # RViz config we saved (includes Marker display on /grasp_marker)
    rviz_config = PathJoinSubstitution([
        FindPackageShare("panda_vision_grasp"),
        "assets",
        "demo.rviz",
    ])

    # MoveIt Panda demo (fake hardware + RViz)
    moveit_demo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            FindPackageShare("moveit_resources_panda_moveit_config"),
            "/launch/demo.launch.py",
        ]),
        launch_arguments={
            "rviz_config": rviz_config,   # <- if your MoveIt uses rviz_config_file, see note below
        }.items(),
    )

    # Static TF: panda_link0 -> camera_color_optical_frame (identity)
    static_tf = Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        arguments=["0", "0", "0", "0", "0", "0", "1",
                   "panda_link0", "camera_color_optical_frame"],
        output="screen",
    )

    # Rosbag playback
    bag_play = ExecuteProcess(
        cmd=["ros2", "bag", "play", bag_path, "--clock"],
        output="screen",
    )

    # SIFT -> /grasp_pixel
    sift = Node(
        package="panda_vision_grasp",
        executable="sift_to_grasp_pixel",
        name="sift_to_grasp_pixel",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}],
    )

    # /grasp_pixel -> /grasp_point_camera
    pixel_to_3d = Node(
        package="panda_vision_grasp",
        executable="pixel_to_3d",
        name="pixel_to_3d",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}],
    )

    # /grasp_point_camera -> /grasp_point_base (panda_link0)
    tf_point = Node(
        package="panda_vision_grasp",
        executable="transform_grasp_point",
        name="transform_grasp_point",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}],
    )

    # Marker: publish /grasp_marker and subscribe to /grasp_point_base via remap
    marker = Node(
        package="panda_vision_grasp",
        executable="grasp_marker",
        name="grasp_marker",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}],
        remappings=[
            ("/grasp_point_camera", "/grasp_point_base"),
        ],
    )

    # Motion: uses /grasp_point_base
    move_to_grasp = Node(
        package="panda_vision_grasp",
        executable="move_to_grasp_pymoveit2",
        name="move_to_grasp_pymoveit2",
        output="screen",
        parameters=[{"use_sim_time": use_sim_time}],
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            "bag_path",
            description="Path to rosbag folder",
        ),
        DeclareLaunchArgument(
            "use_sim_time",
            default_value="true",
            description="Use simulation time (needed for rosbag --clock)",
        ),

        moveit_demo,
        static_tf,
        bag_play,

        sift,
        pixel_to_3d,
        tf_point,
        marker,
        move_to_grasp,
    ])
