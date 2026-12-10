"""sim.py: a robot on a 3 m x 2 m field, simulated in 2D.

The true robot drives an exact 1 m square, four laps (90 s), and stops where it started.
Its sensors see that motion, and each one is wrong in its own way:
  wheel encoders   how far each wheel turned; each wheel slips a little, at random
  IMU (gyro)       how fast the robot turns; noisy, with a small bias
  3 beacons        the distance to each beacon at the field edge; noisy
  camera           where a marker on the wall appears, when it is in view; noisy
And the odometry code was told the wheels are 255 mm apart: they are really 250 mm.

  python3 sim.py --side     the first side only: a pose, and what the wheels make of it
  python3 sim.py            one run: where wheel odometry thinks the robot is, lap by lap
  python3 sim.py --kinds    the two errors one at a time
  python3 sim.py --cloud    300 runs with different random slip: how far apart they end up
  python3 sim.py --filter   the same run, with two Kalman filters next to wheel odometry
  python3 sim.py --filter --push   ... and another robot shoves ours in lap 3
The random numbers are seeded, so you get the same numbers we got.
"""
import sys
import numpy as np

DT = 0.02                                # one step = 20 ms (50 Hz)
SIDE, LAPS = 1.0, 4                      # a 1 m square, four times
START = (1.0, 0.6, 0.0)                  # x, y (m) and heading (rad) on the field
V = 0.25                                 # straight: 0.25 m/s, so one side takes 200 steps
TURN_STEPS = 80                          # each 90° turn on the spot takes 80 steps (1.6 s)
W = (np.pi / 2) / (TURN_STEPS * DT)      # turn rate (rad/s)

TRACK = 0.250                            # real distance between the two wheels (m)
TRACK_ODOM = 0.255                       # what the odometry code was told: 2% too wide
SLIP = 0.05                              # each step, a wheel's distance is off by ~5%
GYRO_NOISE, GYRO_BIAS = 0.02, 0.0005     # rad/s
BEACONS = np.array([[0.0, 0.0], [0.0, 2.0], [3.0, 1.0]])
RANGE_NOISE = 0.02                       # m
MARKER = np.array([3.0, 1.4])            # a marker on the far wall
CAM_FOV, CAM_RANGE, CAM_NOISE = np.radians(30), 2.5, 0.02
PUSH_STEP, PUSH = 2340, 0.10             # --push: at 46.8 s another robot shoves ours 10 cm sideways


def true_motion():
    """The true robot: speed v and turn rate w for every step of the four laps."""
    side = [(V, 0.0)] * round(SIDE / V / DT) + [(0.0, W)] * TURN_STEPS
    return side * 4 * LAPS


def true_path(cmds, push=False):
    x, y, th = START
    path = []
    for k, (v, w) in enumerate(cmds):
        x, y, th = x + v * np.cos(th) * DT, y + v * np.sin(th) * DT, th + w * DT
        if push and k == PUSH_STEP:          # the wheels slide sideways: encoders count nothing
            x, y = x - PUSH * np.sin(th), y + PUSH * np.cos(th)
        path.append((x, y, th))
    return np.array(path)


def encoders(cmds, rng, slip=SLIP):
    """How far each wheel really turned in each step, as the encoders count it."""
    out = []
    for v, w in cmds:
        left, right = (v - w * TRACK / 2) * DT, (v + w * TRACK / 2) * DT
        out.append((left * (1 + slip * rng.standard_normal()),
                    right * (1 + slip * rng.standard_normal())))
    return out


def odometry(wheels, track=TRACK_ODOM):
    """Dead reckoning: add up every small step the wheels report."""
    x, y, th = START
    path = []
    for left, right in wheels:
        d = (left + right) / 2               # how far the middle of the robot moved
        dth = (right - left) / track         # how much it turned
        x += d * np.cos(th + dth / 2)
        y += d * np.sin(th + dth / 2)
        th += dth
        path.append((x, y, th))
    return np.array(path)


def gyro(cmds, rng):
    return [w + GYRO_BIAS + GYRO_NOISE * rng.standard_normal() for v, w in cmds]


def beacon_ranges(pose, rng):
    return np.hypot(*(BEACONS - pose[:2]).T) + RANGE_NOISE * rng.standard_normal(3)


def to_robot(point, pose):
    """A field point, seen from the robot: x ahead, y to the left."""
    dx, dy = point - pose[:2]
    c, s = np.cos(pose[2]), np.sin(pose[2])
    return np.array([c * dx + s * dy, -s * dx + c * dy])


def camera(pose, rng):
    """Where the marker is, seen from the robot; None when it is not in view."""
    m = to_robot(MARKER, pose)
    if m[0] <= 0 or abs(np.arctan2(m[1], m[0])) > CAM_FOV or np.hypot(*m) > CAM_RANGE:
        return None
    return m + CAM_NOISE * rng.standard_normal(2)


class EKF:
    """An extended Kalman filter. State: x, y, heading, speed, turn rate.
    P (the covariance) says how unsure it is about each of them."""

    def __init__(self, pose):
        self.s = np.array([*pose, 0.0, 0.0])
        self.P = np.diag([1e-4, 1e-4, 1e-4, 1e-4, 1e-4])

    def predict(self, dt):
        """Move the estimate forward by dt. The uncertainty grows."""
        x, y, th, v, w = self.s
        self.s = np.array([x + v * np.cos(th) * dt, y + v * np.sin(th) * dt, th + w * dt, v, w])
        F = np.eye(5)
        F[0, 2], F[0, 3] = -v * np.sin(th) * dt, np.cos(th) * dt
        F[1, 2], F[1, 3] = v * np.cos(th) * dt, np.sin(th) * dt
        F[2, 4] = dt
        Q = np.diag([1e-6, 1e-6, 1e-6, (2 * dt) ** 2, (10 * dt) ** 2])
        self.P = F @ self.P @ F.T + Q

    def update(self, z, h, H, R):
        """A measurement z arrives; h is what we expected to see. The uncertainty shrinks."""
        S = H @ self.P @ H.T + R
        K = self.P @ H.T @ np.linalg.inv(S)  # the Kalman gain: how much to trust z
        self.s = self.s + K @ (z - h)
        self.P = (np.eye(5) - K @ H) @ self.P

    def speed(self, v, sigma):
        self.update(np.array([v]), self.s[3:4], np.array([[0, 0, 0, 1.0, 0]]), np.array([[sigma ** 2]]))

    def turn_rate(self, w, sigma):
        self.update(np.array([w]), self.s[4:5], np.array([[0, 0, 0, 0, 1.0]]), np.array([[sigma ** 2]]))

    def beacon(self, i, r, sigma):
        d = self.s[:2] - BEACONS[i]
        expect = np.hypot(*d)
        H = np.array([[d[0] / expect, d[1] / expect, 0, 0, 0]])
        self.update(np.array([r]), np.array([expect]), H, np.array([[sigma ** 2]]))

    def marker(self, m, sigma):
        x, y, th = self.s[:3]
        c, s = np.cos(th), np.sin(th)
        expect = to_robot(MARKER, self.s)
        dx, dy = MARKER - (x, y)
        H = np.array([[-c, -s, -s * dx + c * dy, 0, 0],
                      [s, -c, -c * dx - s * dy, 0, 0]])
        self.update(m, expect, H, np.eye(2) * sigma ** 2)


def run(seed=1, push=False):
    """One run of four laps. Returns every path, and how unsure each filter was."""
    rng = np.random.default_rng(seed)
    cmds = true_motion()
    truth = true_path(cmds, push)
    wheels = encoders(cmds, rng)
    gyros = gyro(cmds, rng)
    odom = odometry(wheels)
    local, glob = EKF(START), EKF(START)    # wheels + gyro; wheels + gyro + beacons + camera
    r = {'truth': truth, 'odom': odom, 'local': [], 'glob': [], 'sd_local': [], 'sd_glob': [], 'seen': []}
    for k, ((left, right), w) in enumerate(zip(wheels, gyros)):
        for f in (local, glob):
            f.predict(DT)
            f.speed((left + right) / 2 / DT, 0.01)
            f.turn_rate(w, GYRO_NOISE)
        if k % 5 == 4:                       # beacons and camera: 10 times a second
            for i, dist in enumerate(beacon_ranges(truth[k], rng)):
                glob.beacon(i, dist, RANGE_NOISE)
            m = camera(truth[k], rng)
            if m is not None:
                glob.marker(m, CAM_NOISE)
                r['seen'].append(k)
        for name, f in (('local', local), ('glob', glob)):
            r[name].append(f.s[:3].copy())
            r['sd_' + name].append(np.sqrt(f.P[0, 0] + f.P[1, 1]))   # position: about how far off
    return {k: np.array(v) for k, v in r.items()}


def err(a, b):
    return np.hypot(a[0] - b[0], a[1] - b[1])


def lap_table():
    """Part 1: where wheel odometry thinks the robot is, at the end of each lap."""
    r = run()
    truth, odom = r['truth'], r['odom']
    n = len(truth) // LAPS
    t = truth[-1]
    print(f'The robot drives a 1 m square, {LAPS} laps, and really stops at ({t[0]:.2f}, {t[1]:.2f}).')
    print('lap   wheel odometry says   off by    heading off')
    for lap in range(1, LAPS + 1):
        o, t = odom[lap * n - 1], truth[lap * n - 1]
        print(f'{lap:>3}   ({o[0]:.2f}, {o[1]:.2f})          {100 * err(o, t):5.1f} cm   {np.degrees(o[2] - t[2]):+6.1f}°')


def filter_table(push=False):
    """Parts 5 and 6: the same run, with the two filters next to wheel odometry."""
    r = run(push=push)
    truth = r['truth']
    n = len(truth) // LAPS
    print('lap   how far off (cm):  wheel odometry   EKF: wheels+gyro   EKF: + beacons + camera')
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        print(f'{lap:>3}                      {100 * err(r["odom"][k], truth[k]):5.1f}'
              f'             {100 * err(r["local"][k], truth[k]):5.1f}'
              f'                    {100 * err(r["glob"][k], truth[k]):5.1f}')
    print(f'the camera saw the marker in {len(r["seen"])} of {len(truth) // 5} frames')


def cloud_runs(runs=300):
    """300 runs that differ only in their random slip; the track width is right this time."""
    cmds = true_motion()
    truth = true_path(cmds)
    n = len(cmds) // LAPS
    ends = []
    for i in range(runs):
        odom = odometry(encoders(cmds, np.random.default_rng(100 + i)), TRACK)
        ends.append([odom[lap * n - 1, :2] for lap in range(1, LAPS + 1)])
    return truth, np.array(ends)


def cloud():
    truth, ends = cloud_runs()
    print('300 runs, only random slip. Where wheel odometry ends each lap (true end: 1.00, 0.60):')
    for lap in range(LAPS):
        pts = ends[:, lap]
        spread = np.sqrt(np.mean(np.sum((pts - pts.mean(axis=0)) ** 2, axis=1)))
        far = np.max(np.hypot(*(pts - truth[-1, :2]).T))
        print(f'lap {lap + 1}: average ({pts[:, 0].mean():.2f}, {pts[:, 1].mean():.2f}),'
              f' typically {100 * spread:.1f} cm from it, the farthest {100 * far:.1f} cm')


def kinds():
    """Part 3: the two errors one at a time. Only the wrong track width; then only random slip."""
    cmds = true_motion()
    truth = true_path(cmds)
    n = len(cmds) // LAPS
    only_track = odometry(encoders(cmds, np.random.default_rng(1), slip=0.0))
    _, ends = cloud_runs()
    print('lap   only the track width (no slip)   only random slip (300 runs, right track width)')
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        typical = np.sqrt(np.mean(np.sum((ends[:, lap - 1] - truth[k, :2]) ** 2, axis=1)))
        print(f'{lap:>3}   {100 * err(only_track[k], truth[k]):5.1f} cm, heading '
              f'{np.degrees(only_track[k, 2] - truth[k, 2]):+5.1f}°         typically {100 * typical:.1f} cm off')


def side():
    """Part 1: what a pose is, and what odometry does, on the first side of the square only."""
    cmds = true_motion()[:round(SIDE / V / DT)]                  # one straight 1 m side
    truth = true_path(cmds)
    odom = odometry(encoders(cmds, np.random.default_rng(1)))   # the same random slip as Part 1
    pose = lambda p: f'({p[0]:.2f}, {p[1]:.2f}, {np.degrees(p[2]):5.1f}°)'
    print(f'start: x {START[0]:.2f} m, y {START[1]:.2f} m, heading {START[2]:.0f}°')
    print('                     true pose (x, y, heading)   wheel odometry says')
    for k in range(49, len(cmds), 50):                           # every 0.25 m
        print(f'drove {(k + 1) * V * DT:.2f} m         {pose(truth[k])}       {pose(odom[k])}')


if __name__ == '__main__':
    if '--side' in sys.argv:
        side()
    elif '--cloud' in sys.argv:
        cloud()
    elif '--kinds' in sys.argv:
        kinds()
    elif '--filter' in sys.argv:
        filter_table(push='--push' in sys.argv)
    else:
        lap_table()
