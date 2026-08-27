# ROS 2 OpenCV Object Detection Demo

A small ROS 2 Python project that publishes frames from a camera, detects a
configured colour with OpenCV, and publishes an annotated result. It is aimed
at learning and portfolio demonstration rather than production use.


## Repository layout

```text
src/opencv_object_detection/
├── launch/camera_detection.launch.py
├── opencv_object_detection/
│   ├── camera_publisher.py
│   └── object_detector.py
├── resource/opencv_object_detection
├── package.xml
├── setup.cfg
└── setup.py
```

