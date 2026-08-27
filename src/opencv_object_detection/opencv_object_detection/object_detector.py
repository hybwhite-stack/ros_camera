"""Detect a configured colour in ROS image messages using OpenCV."""

import cv2
from cv_bridge import CvBridge, CvBridgeError
import numpy as np
from rclpy.node import Node
import rclpy
from sensor_msgs.msg import Image
from std_msgs.msg import String


COLOUR_RANGES = {
    'blue': [(np.array([100, 100, 70]), np.array([130, 255, 255]))],
    'green': [(np.array([40, 70, 70]), np.array([85, 255, 255]))],
    # Red crosses the HSV hue boundary, so it uses two ranges.
    'red': [
        (np.array([0, 100, 70]), np.array([10, 255, 255])),
        (np.array([170, 100, 70]), np.array([180, 255, 255])),
    ],
}


class ObjectDetector(Node):
    """Subscribe to camera images and publish detection overlays and status."""

    def __init__(self):
        super().__init__('object_detector')
        self.declare_parameter('target_colour', 'blue')
        self.declare_parameter('min_contour_area', 500.0)

        self.target_colour = self.get_parameter('target_colour').value.lower()
        self.min_contour_area = self.get_parameter('min_contour_area').value
        if self.target_colour not in COLOUR_RANGES:
            choices = ', '.join(COLOUR_RANGES)
            raise ValueError(f'target_colour must be one of: {choices}')
        if self.min_contour_area <= 0:
            raise ValueError('min_contour_area must be greater than zero')

        self.bridge = CvBridge()
        self.subscription = self.create_subscription(
            Image, '/camera/image_raw', self.image_callback, 10)
        self.image_publisher = self.create_publisher(
            Image, '/detection/image_annotated', 10)
        self.status_publisher = self.create_publisher(String, '/detection/status', 10)
        self.get_logger().info(
            f"Detecting {self.target_colour} regions larger than "
            f'{self.min_contour_area:.0f} pixels.')

    def image_callback(self, message):
        """Find the largest valid colour region and publish an annotated image."""
        try:
            frame = self.bridge.imgmsg_to_cv2(message, desired_encoding='bgr8')
        except CvBridgeError as error:
            self.get_logger().error(f'Image conversion failed: {error}')
            return

        mask = self.make_colour_mask(frame)
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        output = frame.copy()
        valid_contours = [c for c in contours if cv2.contourArea(c) >= self.min_contour_area]

        if valid_contours:
            largest = max(valid_contours, key=cv2.contourArea)
            x, y, width, height = cv2.boundingRect(largest)
            area = cv2.contourArea(largest)
            cv2.rectangle(output, (x, y), (x + width, y + height), (0, 255, 0), 2)
            cv2.putText(
                output, f'{self.target_colour}: {area:.0f}px', (x, max(y - 10, 20)),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            status = f'Detected {self.target_colour}; area={area:.0f}px; box=({x}, {y}, {width}, {height})'
        else:
            status = f'No {self.target_colour} object detected.'

        annotated = self.bridge.cv2_to_imgmsg(output, encoding='bgr8')
        annotated.header = message.header
        self.image_publisher.publish(annotated)
        self.status_publisher.publish(String(data=status))

    def make_colour_mask(self, frame):
        """Return a cleaned binary mask for the selected HSV colour range."""
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        mask = np.zeros(hsv.shape[:2], dtype=np.uint8)
        for lower, upper in COLOUR_RANGES[self.target_colour]:
            mask = cv2.bitwise_or(mask, cv2.inRange(hsv, lower, upper))

        kernel = np.ones((5, 5), dtype=np.uint8)
        return cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)


def main(args=None):
    rclpy.init(args=args)
    node = None
    try:
        node = ObjectDetector()
        rclpy.spin(node)
    except ValueError as error:
        if node is not None:
            node.get_logger().error(str(error))
        else:
            print(f'object_detector failed: {error}')
    except KeyboardInterrupt:
        pass
    finally:
        if node is not None:
            node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

