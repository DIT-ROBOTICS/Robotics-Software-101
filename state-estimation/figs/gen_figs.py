"""gen_figs.py: realistic 2D robot simulation and SVG figure generator for Course 04.

Kept out of code/ (members read the figures and tables on the page, not this script).
Run in dit-course:
  docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w dit-course \
      python3 state-estimation/figs/gen_figs.py
"""
import os
import numpy as np

# ---------------- Realistic simulation assumptions ----------------
DT = 0.02                                # 50 Hz chassis odometry & EKF predict
SIDE, LAPS = 1.0, 4                      # 1 m square, 4 laps (~90 s match)
START = (1.0, 0.5, 0.0)                  # (x, y, heading) on 3 x 2 m field
V = 0.25                                 # 0.25 m/s straight speed (4 s per side)
TURN_STEPS = 80                          # 1.6 s per 90 deg turn
W = (np.pi / 2) / (TURN_STEPS * DT)      # turn rate (rad/s)

# Wheel odometry: systematic calibration errors + small encoder noise + discrete slip events
TRACK = 0.250                            # true track width (m)
TRACK_ODOM = 0.253                       # assumed track width (+1.2%, tyre contact patch)
RAD_ERR_L = +0.001                       # +0.1% left wheel effective radius error (0.05 mm on 50 mm wheel)
RAD_ERR_R = -0.001                       # -0.1% right wheel effective radius error (wear / load asymmetry)
ENC_NOISE = 0.005                        # 0.5% per-step baseline rolling / quantization noise
SLIP_RATE = 0.15                         # Poisson rate of discrete slip events (events/s, ~3.4/lap)
SLIP_DUR_STEPS = 15                      # 0.30 s per slip burst (seams, starts, corner torque)
SLIP_STD = 0.12                          # 12% traction loss during a slip burst (clipped to +-35%)

# MEMS gyro (BMI088 / MPU-6050 class, after startup zero-rate calibration)
GYRO_NOISE = 0.003                       # rad/s (0.17 deg/s RMS; datasheet ~0.0015 + chassis vibration)
GYRO_BIAS = 0.001                        # rad/s (0.06 deg/s = 3.4 deg/min residual thermal/boot bias)

# 2D LiDAR seeing 3 passive beacon posts (YDLIDAR / RPLIDAR class, 10 Hz)
BEACONS = np.array([[0.0, 0.0], [0.0, 2.0], [3.0, 1.0]])
LIDAR_PERIOD = 5                         # 10 Hz (every 5 steps)
RANGE_NOISE = 0.020                      # 2.0 cm range 1-sigma (datasheet <=2 cm + post centroid fit)
BEARING_NOISE = np.radians(0.5)          # 0.5 deg (0.0087 rad) bearing 1-sigma

# Monocular camera + 10 cm ArUco marker on far wall (10 Hz when in view)
MARKER = np.array([3.0, 1.4])
CAM_FOV, CAM_RANGE = np.radians(30), 2.5
CAM_NOISE_DEPTH = 0.030                  # 3.0 cm along optical axis (~1 px corner noise at ~1.5 m)
CAM_NOISE_LAT = 0.015                    # 1.5 cm lateral

# Disturbance in push scenario
PUSH_STEP, PUSH = 2340, 0.10             # 10 cm sideways push at t = 46.8 s (lap 3)

# ---------------- SVG helpers ----------------
INK, MUTED, GRID = '#0d1b2a', '#5a6779', '#d9dfe7'
TRUTH, ODOM, LOCAL, GLOB, SENSOR = INK, '#c4561c', '#00897b', '#2266d3', '#8a6500'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def label(x, y, en, zh, size=12, fill=MUTED, anchor='start', weight=400):
    a = f'x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
    if weight != 400:
        a += f' font-weight="{weight}"'
    if zh is None or zh == en:
        return f'<text {a}>{en}</text>'
    return f'<text {a} lang="en">{en}</text><text {a} lang="zh-Hant">{zh}</text>'


def polyline(pts, color, width=2.0, dash=None, opacity=1.0):
    d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    extra = f' stroke-dasharray="{dash}"' if dash else ''
    extra += f' opacity="{opacity}"' if opacity < 1 else ''
    return (f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
            f' stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def save_svg(name, w, h, aria, body):
    os.makedirs(OUT, exist_ok=True)
    head = f'<svg class="fig" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}"'
    with open(os.path.join(OUT, name + '.page.svg'), 'w') as f:
        f.write(head + '>\n' + '\n'.join(body) + '\n</svg>\n')


def legend(x, y, items, gap=24):
    out = []
    for i, (color, en, zh, dash) in enumerate(items):
        yy = y + i * gap
        out.append(polyline([(x, yy - 4), (x + 26, yy - 4)], color, 3 if not dash else 2.2, dash))
        out.append(label(x + 34, yy, en, zh, 12.5, INK))
    return out


class Field:
    def __init__(self, x0, y0, x1, y1, scale, left=50, top=20):
        self.x0, self.y0, self.x1, self.y1, self.k = x0, y0, x1, y1, scale
        self.left, self.top = left, top
        self.w = (x1 - x0) * scale
        self.h = (y1 - y0) * scale

    def p(self, x, y):
        return self.left + (x - self.x0) * self.k, self.top + (self.y1 - y) * self.k

    def frame(self, step=0.5, ticks=True):
        out = [f'<rect x="{self.left}" y="{self.top}" width="{self.w:.0f}" height="{self.h:.0f}"'
               f' fill="#fff" stroke="{GRID}"/>']
        n = round((self.x1 - self.x0) / step)
        for i in range(n + 1):
            x = self.x0 + i * step
            a, _ = self.p(x, 0)
            if 0 < i < n:
                out.append(f'<path d="M{a:.1f} {self.top} V{self.top + self.h:.0f}" stroke="{GRID}" stroke-width="1"/>')
            if ticks:
                out.append(label(a, self.top + self.h + 22, f'{x:g}', None, 11, anchor='middle'))
        n = round((self.y1 - self.y0) / step)
        for i in range(n + 1):
            y = self.y0 + i * step
            _, b = self.p(0, y)
            if 0 < i < n:
                out.append(f'<path d="M{self.left} {b:.1f} H{self.left + self.w:.0f}" stroke="{GRID}" stroke-width="1"/>')
            if ticks:
                out.append(label(self.left - 14, b + 4, f'{y:g}', None, 11, anchor='end'))
        return out


# ---------------- Simulation core ----------------
def true_motion():
    side = [(V, 0.0)] * round(SIDE / V / DT) + [(0.0, W)] * TURN_STEPS
    return side * 4 * LAPS


def true_path(cmds, push=False):
    x, y, th = START
    path = []
    for k, (v, w) in enumerate(cmds):
        x, y, th = x + v * np.cos(th) * DT, y + v * np.sin(th) * DT, th + w * DT
        if push and k == PUSH_STEP:
            x, y = x - PUSH * np.sin(th), y + PUSH * np.cos(th)
        path.append((x, y, th))
    return np.array(path)


def encoders(cmds, rng, use_slip=True, rad_err=(RAD_ERR_L, RAD_ERR_R)):
    """Simulate wheel encoder distances with systematic radius error, small rolling noise,
    and correlated discrete slip bursts."""
    n = len(cmds)
    slip_l = np.zeros(n)
    slip_r = np.zeros(n)
    if use_slip:
        k = 0
        while k < n:
            if rng.random() < SLIP_RATE * DT:
                mag = float(np.clip(rng.normal(0.0, SLIP_STD), -0.35, 0.35))
                end = min(n, k + SLIP_DUR_STEPS)
                if rng.random() < 0.5:
                    slip_l[k:end] += mag
                else:
                    slip_r[k:end] += mag
                k = end  # non-overlapping bursts
            else:
                k += 1
    out = []
    rl, rr = rad_err
    for k, (v, w) in enumerate(cmds):
        left_true = (v - w * TRACK / 2) * DT
        right_true = (v + w * TRACK / 2) * DT
        nl = ENC_NOISE * rng.standard_normal() if use_slip else 0.0
        nr = ENC_NOISE * rng.standard_normal() if use_slip else 0.0
        # encoder measures wheel rotation scaled by assumed radius + slip + small noise
        left = left_true * (1.0 + rl + slip_l[k] + nl)
        right = right_true * (1.0 + rr + slip_r[k] + nr)
        out.append((left, right))
    return out


def odometry(wheels, track=TRACK_ODOM):
    x, y, th = START
    path = []
    for left, right in wheels:
        d = (left + right) / 2
        dth = (right - left) / track
        x += d * np.cos(th + dth / 2)
        y += d * np.sin(th + dth / 2)
        th += dth
        path.append((x, y, th))
    return np.array(path)


def gyro(cmds, rng):
    return [w + GYRO_BIAS + GYRO_NOISE * rng.standard_normal() for _, w in cmds]


def beacon_scan(pose, rng):
    """2D LiDAR range & bearing to each beacon in the robot's frame."""
    x, y, th = pose
    dx = BEACONS[:, 0] - x
    dy = BEACONS[:, 1] - y
    r = np.hypot(dx, dy) + RANGE_NOISE * rng.standard_normal(len(BEACONS))
    phi = wrap(np.arctan2(dy, dx) - th + BEARING_NOISE * rng.standard_normal(len(BEACONS)))
    return list(zip(r, phi))


def to_robot(point, pose):
    dx, dy = point - pose[:2]
    c, s = np.cos(pose[2]), np.sin(pose[2])
    return np.array([c * dx + s * dy, -s * dx + c * dy])


def camera(pose, rng):
    m = to_robot(MARKER, pose)
    if m[0] <= 0 or abs(np.arctan2(m[1], m[0])) > CAM_FOV or np.hypot(*m) > CAM_RANGE:
        return None
    noise = np.array([CAM_NOISE_DEPTH * rng.standard_normal(),
                      CAM_NOISE_LAT * rng.standard_normal()])
    return m + noise


class EKF:
    """5-state 2D EKF: [x, y, theta, v, omega]."""

    def __init__(self, pose):
        self.s = np.array([*pose, 0.0, 0.0], dtype=float)
        self.P = np.diag([1e-4, 1e-4, 1e-4, 1e-4, 1e-4])

    def predict(self, dt):
        x, y, th, v, w = self.s
        self.s = np.array([x + v * np.cos(th) * dt,
                           y + v * np.sin(th) * dt,
                           wrap(th + w * dt), v, w])
        F = np.eye(5)
        F[0, 2], F[0, 3] = -v * np.sin(th) * dt, np.cos(th) * dt
        F[1, 2], F[1, 3] = v * np.cos(th) * dt, np.sin(th) * dt
        F[2, 4] = dt
        # Process noise accounts for unmodelled slip & acceleration changes
        Q = np.diag([1e-6, 1e-6, 1e-6, (1.5 * dt) ** 2, (8.0 * dt) ** 2])
        self.P = F @ self.P @ F.T + Q

    def update(self, y_innov, H, R):
        S = H @ self.P @ H.T + R
        K = self.P @ H.T @ np.linalg.inv(S)
        self.s = self.s + K @ y_innov
        self.s[2] = wrap(self.s[2])
        I_KH = np.eye(5) - K @ H
        self.P = I_KH @ self.P @ I_KH.T + K @ R @ K.T  # Joseph form

    def speed(self, v, sigma):
        H = np.array([[0, 0, 0, 1.0, 0]])
        self.update(np.array([v - self.s[3]]), H, np.array([[sigma ** 2]]))

    def turn_rate(self, w, sigma):
        H = np.array([[0, 0, 0, 0, 1.0]])
        self.update(np.array([w - self.s[4]]), H, np.array([[sigma ** 2]]))

    def beacon_rb(self, i, r_meas, phi_meas, sigma_r, sigma_phi):
        x, y, th = self.s[:3]
        dx = BEACONS[i, 0] - x
        dy = BEACONS[i, 1] - y
        q = dx * dx + dy * dy
        sq = np.sqrt(q)
        h_r = sq
        h_phi = wrap(np.arctan2(dy, dx) - th)
        y_innov = np.array([r_meas - h_r, wrap(phi_meas - h_phi)])
        H = np.array([[-dx / sq, -dy / sq, 0.0, 0.0, 0.0],
                      [dy / q, -dx / q, -1.0, 0.0, 0.0]])
        R = np.diag([sigma_r ** 2, sigma_phi ** 2])
        self.update(y_innov, H, R)

    def marker(self, m, sigma_depth, sigma_lat):
        x, y, th = self.s[:3]
        c, s = np.cos(th), np.sin(th)
        expect = to_robot(MARKER, self.s)
        dx, dy = MARKER - (x, y)
        H = np.array([[-c, -s, -s * dx + c * dy, 0.0, 0.0],
                      [s, -c, -c * dx - s * dy, 0.0, 0.0]])
        R = np.diag([sigma_depth ** 2, sigma_lat ** 2])
        self.update(m - expect, H, R)


def run(seed=9, push=False):
    rng = np.random.default_rng(seed)
    cmds = true_motion()
    truth = true_path(cmds, push)
    wheels = encoders(cmds, rng)
    gyros = gyro(cmds, rng)
    odom = odometry(wheels)
    local, glob = EKF(START), EKF(START)
    r = {'truth': truth, 'odom': odom, 'local': [], 'glob': [],
         'sd_local': [], 'sd_glob': [], 'seen': []}
    for k, ((left, right), w) in enumerate(zip(wheels, gyros)):
        for f in (local, glob):
            f.predict(DT)
            f.speed((left + right) / 2 / DT, 0.025)
            f.turn_rate(w, GYRO_NOISE)
        if k % LIDAR_PERIOD == LIDAR_PERIOD - 1:
            for i, (dist, ang) in enumerate(beacon_scan(truth[k], rng)):
                glob.beacon_rb(i, dist, ang, RANGE_NOISE, BEARING_NOISE)
            m = camera(truth[k], rng)
            if m is not None:
                glob.marker(m, CAM_NOISE_DEPTH, CAM_NOISE_LAT)
                r['seen'].append(k)
        for name, f in (('local', local), ('glob', glob)):
            r[name].append(f.s[:3].copy())
            r['sd_' + name].append(np.sqrt(f.P[0, 0] + f.P[1, 1]))
    return {k: np.array(v) for k, v in r.items()}


def err(a, b):
    return np.hypot(a[0] - b[0], a[1] - b[1])


def cloud_runs(runs=300):
    cmds = true_motion()
    truth = true_path(cmds)
    n = len(cmds) // LAPS
    ends = []
    for i in range(runs):
        wheels = encoders(cmds, np.random.default_rng(200 + i), use_slip=True, rad_err=(0.0, 0.0))
        odom = odometry(wheels, TRACK)
        ends.append([odom[lap * n - 1, :2] for lap in range(1, LAPS + 1)])
    return truth, np.array(ends)


def field_extras(f):
    out = []
    for bx, by in BEACONS:
        x, y = f.p(bx, by)
        out.append(f'<rect x="{x - 7:.0f}" y="{y - 7:.0f}" width="14" height="14" rx="2" fill="#f6edd0" stroke="{SENSOR}" stroke-width="1.5"/>')
    x, y = f.p(*MARKER)
    out.append(f'<rect x="{x - 5:.0f}" y="{y - 12:.0f}" width="10" height="24" fill="#fff" stroke="{SENSOR}" stroke-width="2"/>')
    out.append(f'<path d="M{x - 5:.0f} {y:.0f} H{x + 5:.0f}" stroke="{SENSOR}" stroke-width="2"/>')
    return out


def make_puzzle_svg(r):
    f = Field(0, 0, 3, 2, 200, left=56, top=34)
    body = f.frame()
    body += field_extras(f)
    n = len(r['truth']) // LAPS
    lap1 = [START[:2]] + [(x, y) for x, y, _ in r['truth'][:n][200 - 1::280]]
    body.append(polyline([f.p(x, y) for x, y in lap1], TRUTH, 3))
    body.append(polyline([f.p(x, y) for x, y, _ in r['odom'][::20]], ODOM, 1.8))
    errs = []
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        x, y = f.p(*r['odom'][k, :2])
        errs.append(100 * err(r['odom'][k], r['truth'][k]))
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="{ODOM}" stroke-width="2"/>')
        body.append(label(x - 10, y + 4, str(lap), None, 12, ODOM, 'end', 700))
    x, y = f.p(*START[:2])
    body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{INK}"/>')
    body.append(label(x + 8, y + 22, 'start and true end', '起點，也是真正的終點', 12, INK, 'start', 700))
    for i, (bx, by) in enumerate(BEACONS):
        x, y = f.p(bx, by)
        if bx < 1:
            body.append(label(x + 12, y + (-10 if by < 1 else 22), f'beacon {i + 1}', f'信標 {i + 1}', 11.5, SENSOR))
        else:
            body.append(label(x - 12, y + 22, f'beacon {i + 1}', f'信標 {i + 1}', 11.5, SENSOR, 'end'))
    x, y = f.p(*MARKER)
    body.append(label(x - 12, y + 4, 'marker', '標記', 11.5, SENSOR, 'end'))
    lx = f.left + f.w + 24
    body += legend(lx, 40, [(TRUTH, 'true path: a 1 m square', '真正的路徑：1 m 的正方形', None),
                            (ODOM, 'wheel odometry, 4 laps', '輪子 odometry，4 圈', None)])
    body.append(f'<circle cx="{lx + 13}" cy="100" r="5" fill="#fff" stroke="{ODOM}" stroke-width="2"/>')
    body.append(label(lx + 34, 104, 'where odometry thinks', 'odometry 以為的', 12.5, INK))
    body.append(label(lx + 34, 120, 'each lap ended', '每圈終點', 12.5, INK))
    body.append(label(f.left + f.w / 2, f.top + f.h + 42, 'x (m)', None, 11.5, MUTED, 'middle'))
    body.append(label(f.left - 14, f.top - 14, 'y (m)', None, 11.5, MUTED, 'end'))
    save_svg('puzzle', 880, 492,
             f'The 3 by 2 metre field with three passive beacon posts at its edges and a marker on the right wall. '
             f'The true path is a 1 metre square that returns to the start. Wheel odometry for four laps starts on '
             f'the square, then drifts further every lap; its lap ends are {errs[0]:.0f}, {errs[1]:.0f}, {errs[2]:.0f} '
             f'and {errs[3]:.0f} centimetres from the start.', body)


def make_cloud_svg(truth, ends):
    panels, half, size = 4, 0.20, 170  # 40 x 40 cm box so slip cloud fills panels cleanly
    k = size / (2 * half)
    body = []
    centre = np.array(START[:2])
    inside_counts = []
    for i in range(panels):
        left, top = 20 + i * (size + 20), 34
        body.append(f'<rect x="{left}" y="{top}" width="{size}" height="{size}" fill="#fff" stroke="{GRID}"/>')
        for g in (-0.1, 0.1):
            body.append(f'<path d="M{left + (g + half) * k:.1f} {top} V{top + size}" stroke="{GRID}"/>')
            body.append(f'<path d="M{left} {top + (g + half) * k:.1f} H{left + size}" stroke="{GRID}"/>')
        pts = ends[:, i]
        P = lambda q: (left + (q[0] - centre[0] + half) * k, top + (half - (q[1] - centre[1])) * k)
        # clip dots inside panel
        clip_id = f'cl-{i}'
        body.append(f'<defs><clipPath id="{clip_id}"><rect x="{left}" y="{top}" width="{size}" height="{size}"/></clipPath></defs>')
        dots = ''.join('M{:.1f} {:.1f}h0'.format(*P(q)) for q in pts)
        body.append(f'<g clip-path="url(#{clip_id})"><path d="{dots}" stroke="{ODOM}" stroke-width="3.0" stroke-linecap="round" opacity=".52"/>')
        cov = np.cov(pts.T)
        vals, vecs = np.linalg.eigh(cov)
        ang = np.degrees(np.arctan2(vecs[1, 1], vecs[0, 1]))
        rx, ry = 2 * np.sqrt(vals[1]) * k, 2 * np.sqrt(vals[0]) * k
        mx, my = P(pts.mean(axis=0))
        body.append(f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({-ang:.1f} {mx:.1f} {my:.1f})"'
                    f' fill="none" stroke="{GLOB}" stroke-width="2.2"/></g>')
        d = pts - pts.mean(axis=0)
        m2 = np.einsum('ij,jk,ik->i', d, np.linalg.inv(cov), d)
        inside_counts.append(int((m2 <= 4).sum()))
        cx, cy = P(centre)
        body.append(f'<path d="M{cx - 6:.1f} {cy:.1f} H{cx + 6:.1f} M{cx:.1f} {cy - 6:.1f} V{cy + 6:.1f}" stroke="{INK}" stroke-width="2"/>')
        body.append(label(left, top - 10, f'after lap {i + 1}', f'第 {i + 1} 圈後', 13, INK, 'start', 700))
        sd = np.sqrt(np.mean(np.sum((pts - centre) ** 2, axis=1)))
        body.append(label(left + size, top - 10, f'± {100 * sd:.1f} cm', None, 12, GLOB, 'end', 700))
    y = 34 + size + 22
    body.append(label(20, y, 'Each dot: where one of 300 runs ended, by wheel odometry (slip events only). Cross: true end. Ellipse: 2σ.',
                      '每個點：300 次執行中的一次，odometry 算出的終點（僅打滑事件）。十字：真正終點。橢圓：2σ。', 12, MUTED))
    body.append(label(20, y + 18, 'Every square is 40 × 40 cm, grid lines every 10 cm.',
                      '每個方格是 40 × 40 cm，格線每 10 cm 一條。', 12, MUTED))
    save_svg('cloud', 780, 266,
             'Four panels, after laps 1 to 4. Each shows 300 dots, the end points of 300 odometry runs with '
             'discrete wheel slip events (and right calibration), around the true end point, with a 2-sigma ellipse. '
             'The cloud and the ellipse grow every lap.', body)
    return inside_counts


def make_errors_svg(r_push):
    t = np.arange(1, len(r_push['truth']) + 1) * DT
    left, top, w, h = 56, 34, 620, 220
    e_odom = np.hypot(*(r_push['odom'][:, :2] - r_push['truth'][:, :2]).T)
    e_loc = np.hypot(*(r_push['local'][:, :2] - r_push['truth'][:, :2]).T)
    e_glob = np.hypot(*(r_push['glob'][:, :2] - r_push['truth'][:, :2]).T)
    ymax_cm = int(np.ceil(max(e_odom.max(), e_loc.max(), 0.35) * 100 / 10) * 10)
    ymax = ymax_cm / 100.0
    T = lambda s: left + s / 90 * w
    E = lambda e: top + h - min(e, ymax) / ymax * h
    body = []
    step_cm = 10 if ymax_cm <= 60 else 20
    for c in range(0, ymax_cm + 1, step_cm):
        body.append(f'<path d="M{left} {E(c / 100):.1f} H{left + w}" stroke="{GRID}"/>')
        body.append(label(left - 8, E(c / 100) + 4, str(c), None, 11, MUTED, 'end'))
    for s in range(0, 91, 10):
        body.append(label(T(s), top + h + 17, str(s), None, 11, MUTED, 'middle'))
    for lap in range(1, 4):
        x = T(lap * 22.4)
        body.append(f'<path d="M{x:.1f} {top} V{top + h}" stroke="{GRID}" stroke-dasharray="3 4"/>')
    for lap in range(4):
        body.append(label(T(lap * 22.4 + 11.2), top + 14, f'lap {lap + 1}', f'第 {lap + 1} 圈', 11, MUTED, 'middle'))
    xp = T(PUSH_STEP * DT)
    body.append(f'<path d="M{xp:.1f} {top + 20} V{top + h}" stroke="{INK}" stroke-width="1.5"/>')
    body.append(label(xp + 5, top + 34, 'pushed 10 cm', '被推了 10 cm', 12, INK, 'start', 700))
    for e_arr, color in ((e_odom, ODOM), (e_loc, LOCAL), (e_glob, GLOB)):
        body.append(polyline([(T(a), E(b)) for a, b in zip(t[::20], e_arr[::20])], color, 2.2))
    body.append(f'<path d="M{left} {top + h} H{left + w} M{left} {top} V{top + h}" stroke="{INK}"/>')
    body.append(label(left + w / 2, top + h + 36, 'time (s)', '時間（s）', 12, MUTED, 'middle'))
    body.append(label(left - 8, top - 14, 'cm off', '差幾 cm', 12, MUTED, 'end'))
    body += legend(left + w + 20, 74, [(ODOM, 'wheel odometry', '輪子 odometry', None),
                                       (LOCAL, 'EKF: wheels + gyro', 'EKF：輪子 + 陀螺儀', None),
                                       (GLOB, 'EKF: + LiDAR beacons', 'EKF：+ 光達信標', None)], 40)
    body.append(label(left + w + 54, 170, '+ camera', '+ 相機', 12.5, INK))
    save_svg('errors', 880, 300,
             'Simulated position error over the 90 second run with a 10 cm sideways push at 46.8 seconds. '
             'Wheel odometry climbs steeply. The wheels-and-gyro EKF drifts slowly until the push, then stays '
             'over 10 cm off. The global EKF with LiDAR beacons and camera spikes at the push and recovers within a second.', body)


def make_ellipses_svg():
    """EKF covariance ellipses along the first 1 m side with LiDAR beacon fixes at 2 s and 4 s only."""
    rng = np.random.default_rng(9)
    cmds = true_motion()[:200]
    truth = true_path(cmds)
    wheels, gyros = encoders(cmds, rng), gyro(cmds, rng)
    f = EKF(START)
    f.P[0, 0] = f.P[1, 1] = 0.015 ** 2
    f.P[2, 2] = np.radians(2.0) ** 2
    left, top, w = 50, 40, 640
    k = w / 1.0
    Px = lambda x, y: (left + (x - START[0]) * k + 10, top + 50 - (y - START[1]) * k)
    body = [f'<path d="M{Px(START[0], START[1])[0]:.1f} {Px(START[0], START[1])[1]:.1f} H{Px(START[0] + 1.0, START[1])[0]:.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 4"/>']
    stamps = []
    for i, ((l, r_w), wz) in enumerate(zip(wheels, gyros)):
        f.predict(DT)
        f.speed((l + r_w) / 2 / DT, 0.025)
        f.turn_rate(wz, GYRO_NOISE)
        fix = i in (99, 199)
        if fix:
            before = f.P[:2, :2].copy(), f.s[:2].copy()
            for b, (dist, ang) in enumerate(beacon_scan(truth[i], rng)):
                f.beacon_rb(b, dist, ang, RANGE_NOISE, BEARING_NOISE)
            stamps.append((i, before, 'before'))
        if i % 25 == 24 or fix:
            stamps.append((i, (f.P[:2, :2].copy(), f.s[:2].copy()), 'fix' if fix else 'pred'))
    for i, (cov, mean), kind in stamps:
        vals, vecs = np.linalg.eigh(cov)
        ang = np.degrees(np.arctan2(vecs[1, 1], vecs[0, 1]))
        rx, ry = 2 * np.sqrt(vals[1]) * k, 2 * np.sqrt(vals[0]) * k
        cx, cy = Px(*mean)
        dash = ' stroke-dasharray="4 3"' if kind == 'before' else ''
        width = 2.6 if kind == 'fix' else 1.6
        body.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({-ang:.1f} {cx:.1f} {cy:.1f})"'
                    f' fill="{"#e3edfb" if kind == "fix" else "none"}" fill-opacity=".75" stroke="{GLOB}" stroke-width="{width}"{dash}/>')
    for i in (99, 199):
        x, _ = Px(*truth[i, :2])
        body.append(f'<circle cx="{x:.1f}" cy="{top + 100}" r="5" fill="{SENSOR}"/>')
        body.append(label(x, top + 122, 'LiDAR beacon fix', '光達信標定位', 12, SENSOR, 'middle', 700))
    x0, y0 = Px(START[0], START[1])
    body.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="4" fill="{INK}"/>')
    body.append(label(x0, top + 104, 'start', '起點', 12, INK, 'start'))
    body.append(label(Px(START[0] + 0.08, START[1])[0], top - 14, 'every 0.5 s, predict only: the ellipse grows, most of all sideways',
                      '每 0.5 s，只有 predict：橢圓變大，橫向長得最多', 12.5, GLOB, 'start', 700))
    body.append(label(left + 10, top + 156, 'dashed: just before a fix · filled: just after · drawn to scale, at 2σ',
                      '虛線：定位前一刻 · 填色：定位後 · 照實際比例畫，2σ', 12, MUTED))
    body.append(f'<path d="M{left + w - 54:.1f} {top + 150} h{0.1 * k:.1f}" stroke="{INK}" stroke-width="2"/>')
    body.append(label(left + w - 54 + 0.05 * k, top + 142, '10 cm', None, 11, INK, 'middle'))
    save_svg('ellipses', 760, 210,
             'The EKF driving the first 1 metre side, its position uncertainty drawn as a 2-sigma ellipse every '
             '0.5 seconds. Between fixes, heading uncertainty leaks sideways so the ellipse grows wider. At 2 s and '
             '4 s a LiDAR beacon range-and-bearing fix arrives and shrinks the dashed ellipse into a small filled one.', body)


def main():
    r = run(seed=9, push=False)
    r_push = run(seed=9, push=True)
    truth = r['truth']
    n = len(truth) // LAPS

    print('=== 1 m STRAIGHT SIDE (Part 1) ===')
    for k in range(49, 200, 50):
        t, o = truth[k], r['odom'][k]
        print(f'drove {(k + 1) * V * DT:.2f} m | true ({t[0]:.2f}, {t[1]:.2f}, {np.degrees(t[2]):.1f}°) '
              f'| odom ({o[0]:.2f}, {o[1]:.2f}, {np.degrees(o[2]):+.1f}°)')

    print('\n=== 4 LAPS WHEEL ODOMETRY (Part 1) ===')
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        t, o = truth[k], r['odom'][k]
        print(f'lap {lap}: odom ({o[0]:.2f}, {o[1]:.2f}) | off {100 * err(o, t):.1f} cm | heading {np.degrees(wrap(o[2] - t[2])):+.1f}°')

    # Map -> odom transform at lap 4 end
    o4 = r['odom'][-1]
    g4 = r['glob'][-1]
    # T_map_odom * T_odom_base = T_map_base => T_map_odom = T_map_base * inv(T_odom_base)
    dth = wrap(g4[2] - o4[2])
    c, s = np.cos(dth), np.sin(dth)
    mo_x = g4[0] - (c * o4[0] - s * o4[1])
    mo_y = g4[1] - (s * o4[0] + c * o4[1])
    print(f'\n=== MAP -> ODOM AT LAP 4 END (Part 6) ===')
    print(f'odom -> base_link: ({o4[0]:.2f}, {o4[1]:.2f}), {np.degrees(o4[2]):+.1f}°')
    print(f'map  -> odom:      ({mo_x:.2f}, {mo_y:.2f}), {np.degrees(dth):+.1f}°')
    print(f'map  -> base_link: ({g4[0]:.2f}, {g4[1]:.2f}), {np.degrees(g4[2]):+.1f}°')

    print('\n=== TWO KINDS OF ERROR (Part 2) ===')
    cmds = true_motion()
    only_cal = odometry(encoders(cmds, np.random.default_rng(7), use_slip=False), TRACK_ODOM)
    _, ends = cloud_runs(300)
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        pts = ends[:, lap - 1]
        rms_slip = np.sqrt(np.mean(np.sum((pts - truth[k, :2]) ** 2, axis=1)))
        print(f'lap {lap}: cal only {100 * err(only_cal[k], truth[k]):.1f} cm, heading {np.degrees(wrap(only_cal[k, 2] - truth[k, 2])):+.1f}° '
              f'| slip events only (300 runs): RMS {100 * rms_slip:.1f} cm')

    print('\n=== EKF COMPARISON: NO PUSH (Part 5) ===')
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        print(f'lap {lap}: odom {100 * err(r["odom"][k], truth[k]):.1f} cm '
              f'| wheels+gyro {100 * err(r["local"][k], truth[k]):.1f} cm (hdg {np.degrees(wrap(r["local"][k, 2] - truth[k, 2])):+.1f}°) '
              f'| global {100 * err(r["glob"][k], truth[k]):.1f} cm')
    print(f'RMS over full 90 s: odom {100 * np.sqrt(np.mean(np.sum((r["odom"][:, :2] - truth[:, :2]) ** 2, axis=1))):.1f} cm, '
          f'wheels+gyro {100 * np.sqrt(np.mean(np.sum((r["local"][:, :2] - truth[:, :2]) ** 2, axis=1))):.1f} cm, '
          f'global {100 * np.sqrt(np.mean(np.sum((r["glob"][:, :2] - truth[:, :2]) ** 2, axis=1))):.1f} cm')

    print('\n=== EKF COMPARISON: WITH 10 cm PUSH AT 46.8 s (Part 5) ===')
    tp = r_push['truth']
    for lap in range(1, LAPS + 1):
        k = lap * n - 1
        print(f'lap {lap}: odom {100 * err(r_push["odom"][k], tp[k]):.1f} cm '
              f'| wheels+gyro {100 * err(r_push["local"][k], tp[k]):.1f} cm '
              f'| global {100 * err(r_push["glob"][k], tp[k]):.1f} cm')
    # Recovery after push
    for dt_s in (0.0, 0.2, 0.5, 1.0, 2.0):
        k = PUSH_STEP + round(dt_s / DT)
        print(f'  t = push + {dt_s:.1f} s: wheels+gyro {100 * err(r_push["local"][k], tp[k]):.1f} cm, '
              f'global {100 * err(r_push["glob"][k], tp[k]):.1f} cm')
    print(f'camera saw marker in {len(r["seen"])} of {len(truth) // LIDAR_PERIOD} frames')

    # Verify worked numeric EKF step (Part 5)
    print('\n=== WORKED NUMERIC EKF STEP VERIFICATION ===')
    x0 = np.array([0.0, 0.0, 0.0])
    P0 = np.diag([0.01, 0.01, 0.01])
    d, dth_step = 1.0, 0.0
    Q_ex = np.diag([0.01, 0.01, 0.01])
    x_pred = np.array([x0[0] + d * np.cos(x0[2]), x0[1] + d * np.sin(x0[2]), x0[2] + dth_step])
    F_ex = np.array([[1.0, 0.0, -d * np.sin(x0[2])],
                     [0.0, 1.0, d * np.cos(x0[2])],
                     [0.0, 0.0, 1.0]])
    P_pred = F_ex @ P0 @ F_ex.T + Q_ex
    bx, by = 3.0, 0.0
    dx, dy = bx - x_pred[0], by - x_pred[1]
    q = dx * dx + dy * dy
    h_ex = np.array([np.sqrt(q), wrap(np.arctan2(dy, dx) - x_pred[2])])
    H_ex = np.array([[-dx / np.sqrt(q), -dy / np.sqrt(q), 0.0],
                     [dy / q, -dx / q, -1.0]])
    z_ex = np.array([1.95, 0.04])
    y_ex = np.array([z_ex[0] - h_ex[0], wrap(z_ex[1] - h_ex[1])])
    R_ex = np.diag([0.005, 0.0025])
    S_ex = H_ex @ P_pred @ H_ex.T + R_ex
    K_ex = P_pred @ H_ex.T @ np.linalg.inv(S_ex)
    x_upd = x_pred + K_ex @ y_ex
    P_upd = (np.eye(3) - K_ex @ H_ex) @ P_pred
    dM2 = float(y_ex @ np.linalg.inv(S_ex) @ y_ex)
    print('P_pred:\n', P_pred)
    print('H:\n', H_ex)
    print('S:\n', S_ex)
    print('K:\n', K_ex)
    print('x_upd:', x_upd)
    print('P_upd:\n', P_upd)
    print('sd before (cm, cm, rad):', np.sqrt(np.diag(P_pred)) * np.array([100, 100, 1]))
    print('sd after  (cm, cm, rad):', np.sqrt(np.diag(P_upd)) * np.array([100, 100, 1]))
    print(f'Mahalanobis d_M^2 = {dM2:.4f}')

    make_puzzle_svg(r)
    inside = make_cloud_svg(truth, ends)
    print('\ncloud points inside 2-sigma ellipse (of 300):', inside)
    make_errors_svg(r_push)
    make_ellipses_svg()
    print('wrote SVGs to', OUT)


if __name__ == '__main__':
    main()
