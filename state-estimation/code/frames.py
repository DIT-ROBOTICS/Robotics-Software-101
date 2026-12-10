"""frames.py: one point, three frames.

The camera sees a marker 1.00 m ahead and 0.20 m to the left. Where is that on the field?
Each frame is a pose (x, y, heading) given in its parent frame; to move a point from a child
frame into its parent, rotate it by the heading, then add the position.

  python3 frames.py
"""
import numpy as np


def to_parent(pose, point):
    """A point in a child frame, expressed in the parent frame."""
    x, y, th = pose
    c, s = np.cos(th), np.sin(th)
    px, py = point
    return np.array([x + c * px - s * py, y + s * px + c * py])


robot_in_odom = (1.20, 0.50, np.radians(30))   # base_link in odom: from the odometry
camera_in_robot = (0.10, 0.00, 0.0)            # camera_link in base_link: where we mounted it

marker_cam = np.array([1.00, 0.20])
marker_robot = to_parent(camera_in_robot, marker_cam)
marker_odom = to_parent(robot_in_odom, marker_robot)
print('marker in camera_link:', marker_cam.round(3))
print('marker in base_link:  ', marker_robot.round(3))
print('marker in odom:       ', marker_odom.round(3))
print('camera in odom:       ', to_parent(robot_in_odom, camera_in_robot[:2]).round(3))
