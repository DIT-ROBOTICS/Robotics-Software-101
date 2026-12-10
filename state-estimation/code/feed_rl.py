"""feed_rl.py: give the simulator's wheel and gyro data to the real robot_localization EKF.

One lap of sim.py, in real time (about 22 s): /wheel/odom gets the wheels' forward speed and
/imu/data the gyro's turn rate, 50 times a second. robot_localization's ekf_node, started with
ekf_odom.yaml, fuses them. At the end we print where it thinks the robot is.

robot_localization is not in the dit-course image. In a throwaway container:
  apt-get update && apt-get install -y ros-humble-robot-localization
  ros2 run robot_localization ekf_node --ros-args --params-file ekf_odom.yaml \
      -p initial_state:="[1.0,0.6,0.0, 0.0,0.0,0.0, 0.0,0.0,0.0, \
                          0.0,0.0,0.0, 0.0,0.0,0.0]" &
  python3 feed_rl.py
"""
import time
import numpy as np
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import Imu
import sim

rng = np.random.default_rng(1)                       # the same seed as sim.py
cmds = sim.true_motion()
cmds = cmds[: len(cmds) // sim.LAPS]                 # one lap
wheels, gyros = sim.encoders(cmds, rng), sim.gyro(cmds, rng)
truth = sim.true_path(cmds)

rclpy.init()
node = Node('feeder')
pub_odom = node.create_publisher(Odometry, '/wheel/odom', 50)
pub_imu = node.create_publisher(Imu, '/imu/data', 50)
latest = {}
node.create_subscription(Odometry, '/odometry/filtered', lambda m: latest.update(m=m), 10)
k = 0
end = None


def tick():
    global k, end
    if k == len(cmds):
        end = latest.get('m')                        # the filter's answer at the last step
    if k >= len(cmds):
        return
    stamp = node.get_clock().now().to_msg()
    odom = Odometry()
    odom.header.stamp, odom.header.frame_id, odom.child_frame_id = stamp, 'odom', 'base_link'
    odom.twist.twist.linear.x = (wheels[k][0] + wheels[k][1]) / 2 / sim.DT
    odom.twist.covariance[0] = 0.01 ** 2             # forward speed: about 1 cm/s off
    imu = Imu()
    imu.header.stamp, imu.header.frame_id = stamp, 'base_link'
    imu.angular_velocity.z = gyros[k]
    imu.angular_velocity_covariance[8] = sim.GYRO_NOISE ** 2
    imu.orientation_covariance[0] = -1.0             # this IMU gives no orientation
    pub_odom.publish(odom)
    pub_imu.publish(imu)
    k += 1


node.create_timer(sim.DT, tick)
t0 = time.time()
while end is None and time.time() - t0 < 40:
    rclpy.spin_once(node, timeout_sec=0.005)
if end is None:
    raise SystemExit('no answer from robot_localization: is ekf_node running?')
p, q = end.pose.pose.position, end.pose.pose.orientation
t = truth[-1]
od = sim.odometry(wheels)[-1]
print(f'after one lap, truly at  ({t[0]:.3f}, {t[1]:.3f})')
print(f'robot_localization says  ({p.x:.3f}, {p.y:.3f})  {100 * np.hypot(p.x - t[0], p.y - t[1]):.1f} cm off,'
      f' heading {np.degrees(2 * np.arctan2(q.z, q.w)):+.1f}°')
print(f'wheel odometry alone     ({od[0]:.3f}, {od[1]:.3f})  {100 * np.hypot(od[0] - t[0], od[1] - t[1]):.1f} cm off')
