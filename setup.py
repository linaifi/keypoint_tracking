from setuptools import setup
import os
from glob import glob

package_name = "panda_vision_grasp"

setup(
    name=package_name,
    version="0.0.1",
    packages=[package_name],
    data_files=[
        # Required ament index
        ("share/ament_index/resource_index/packages", ["resource/" + package_name]),

        # Package manifest
        ("share/" + package_name, ["package.xml"]),

        # Launch files
        (os.path.join("share", package_name, "launch"), glob("launch/*.launch.py")),

        # RViz configs / assets
        (os.path.join("share", package_name, "assets"), glob("assets/*")),
    ],
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="lina",
    maintainer_email="lina@example.com",
    description="Vision-to-grasp pipeline for Franka Panda using SIFT, depth, TF and MoveIt",
    license="MIT",
    tests_require=["pytest"],
    entry_points={
        "console_scripts": [
            "sift_to_grasp_pixel = panda_vision_grasp.sift_to_grasp_pixel:main",
            "pixel_to_3d = panda_vision_grasp.pixel_to_3d:main",
            "transform_grasp_point = panda_vision_grasp.transform_grasp_point:main",
            "grasp_marker = panda_vision_grasp.grasp_marker:main",
            "move_to_grasp_pymoveit2 = panda_vision_grasp.move_to_grasp_pymoveit2:main",
        ],
    },
)
