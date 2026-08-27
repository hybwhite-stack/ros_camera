from glob import glob
from setuptools import find_packages, setup


package_name = 'opencv_object_detection'


setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Project Maintainer',
    maintainer_email='maintainer@example.com',
    description='Simple ROS 2 camera pipeline with OpenCV colour-based object detection.',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'camera_publisher = opencv_object_detection.camera_publisher:main',
            'object_detector = opencv_object_detection.object_detector:main',
        ],
    },
)

