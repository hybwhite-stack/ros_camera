"""Launch the OpenCV camera publisher and colour detector together."""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument(
            'camera_index', default_value='0',
            description='OpenCV camera device index.'),
        DeclareLaunchArgument(
            'frame_rate', default_value='15.0',
            description='Camera publish rate in frames per second.'),
        DeclareLaunchArgument(
            'target_colour', default_value='blue',
            description='Colour to detect: blue, green, or red.'),
        DeclareLaunchArgument(
            'min_contour_area', default_value='500.0',
            description='Minimum contour area in pixels to report a detection.'),
        Node(
            package='opencv_object_detection',
            executable='camera_publisher',
            name='camera_publisher',
            output='screen',
            parameters=[{
                'camera_index': LaunchConfiguration('camera_index'),
                'frame_rate': LaunchConfiguration('frame_rate'),
            }],
        ),
        Node(
            package='opencv_object_detection',
            executable='object_detector',
            name='object_detector',
            output='screen',
            parameters=[{
                'target_colour': LaunchConfiguration('target_colour'),
                'min_contour_area': LaunchConfiguration('min_contour_area'),
            }],
        ),
    ])
