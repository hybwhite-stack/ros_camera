"""Publish frames from an OpenCV camera as ROS 2 image messages."""

import cv2
from cv_bridge import CvBridge
from rclpy.node import Node
import rclpy
from sensor_msgs.msg import Image


class CameraPublisher(Node):
    """Capture a camera stream and publish BGR image frames."""

    def __init__(self):
        super().__init__('camera_publisher')
        self.declare_parameter('camera_index', 0)
        self.declare_parameter('frame_rate', 15.0)

        camera_index = self.get_parameter('camera_index').value
        frame_rate = self.get_parameter('frame_rate').value
        if frame_rate <= 0:
            raise ValueError('frame_rate must be greater than zero')

        self.publisher = self.create_publisher(Image, '/camera/image_raw', 10)
        self.bridge = CvBridge()
        self.camera = cv2.VideoCapture(camera_index)
        if not self.camera.isOpened():
            self.camera.release()
            raise RuntimeError(f'Could not open camera index {camera_index}')

        self.timer = self.create_timer(1.0 / frame_rate, self.publish_frame)
        self.get_logger().info(
            f'Publishing camera index {camera_index} at {frame_rate:.1f} FPS.')

    def publish_frame(self):
        """Read one frame and publish it when the camera returns one."""
        ok, frame = self.camera.read()
        if not ok:
            self.get_logger().warning('Could not read a camera frame.')
            return

        message = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        message.header.stamp = self.get_clock().now().to_msg()
        message.header.frame_id = 'camera'
        self.publisher.publish(message)

    def destroy_node(self):
        """Release the camera before ROS shuts down."""
        if hasattr(self, 'camera'):
            self.camera.release()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = CameraPublisher()
        rclpy.spin(node)
    except (RuntimeError, ValueError) as error:
        if node is not None:
            node.get_logger().error(str(error))
        else:
            print(f'camera_publisher failed: {error}')
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

