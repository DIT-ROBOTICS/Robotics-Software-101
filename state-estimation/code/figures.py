"""figures.py: draws the worksheet's plots from sim.py's runs, as SVG files in out/.

  python3 figures.py       then open out/*.svg in a browser
The runs are the same seeded runs sim.py prints, so the plots and the tables agree.
"""
import contextlib
import io
import numpy as np
import sim
import trilat
from svgplot import Field, label, polyline, save, legend, INK, MUTED, GRID

TRUTH, ODOM, LOCAL, GLOB, SENSOR = INK, '#c4561c', '#7b3fe4', '#2266d3', '#8a6500'


def field_extras(f, beacons=True):
    out = []
    if beacons:
        for i, (bx, by) in enumerate(sim.BEACONS):
            x, y = f.p(bx, by)
            out.append(f'<rect x="{x - 7:.0f}" y="{y - 7:.0f}" width="14" height="14" rx="2" fill="#f6edd0" stroke="{SENSOR}" stroke-width="1.5"/>')
        x, y = f.p(*sim.MARKER)
        out.append(f'<rect x="{x - 5:.0f}" y="{y - 12:.0f}" width="10" height="24" fill="#fff" stroke="{SENSOR}" stroke-width="2"/>')
        out.append(f'<path d="M{x - 5:.0f} {y:.0f} H{x + 5:.0f}" stroke="{SENSOR}" stroke-width="2"/>')
    return out


def puzzle():
    r = sim.run()
    f = Field(0, 0, 3, 2, 200, left=56, top=34)
    body = f.frame()
    body += field_extras(f)
    n = len(r['truth']) // sim.LAPS
    lap1 = [sim.START[:2]] + [(x, y) for x, y, _ in r['truth'][:n][200 - 1::280]]   # the four corners
    body.append(polyline([f.p(x, y) for x, y in lap1], TRUTH, 3))                  # every lap is the same square
    body.append(polyline([f.p(x, y) for x, y, _ in r['odom'][::20]], ODOM, 1.8))
    for lap in range(1, sim.LAPS + 1):
        x, y = f.p(*r['odom'][lap * n - 1, :2])
        body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="#fff" stroke="{ODOM}" stroke-width="2"/>')
        body.append(label(x - 10, y + 4, str(lap), None, 12, ODOM, 'end', 700))
    x, y = f.p(*sim.START[:2])
    body.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{INK}"/>')
    body.append(label(x + 8, y + 22, 'start and true end', '起點，也是真正的終點', 12, INK, 'start', 700))
    for i, (bx, by) in enumerate(sim.BEACONS):
        x, y = f.p(bx, by)
        if bx < 1:
            body.append(label(x + 12, y + (-10 if by < 1 else 22), f'beacon {i + 1}', f'信標 {i + 1}', 11.5, SENSOR))
        else:
            body.append(label(x - 12, y + 22, f'beacon {i + 1}', f'信標 {i + 1}', 11.5, SENSOR, 'end'))
    x, y = f.p(*sim.MARKER)
    body.append(label(x - 12, y + 4, 'marker', '標記', 11.5, SENSOR, 'end'))
    lx = f.left + f.w + 24
    body += legend(lx, 40, [(TRUTH, 'true path: a 1 m square', '真正的路徑：1 m 的正方形', None),
                            (ODOM, 'wheel odometry, 4 laps', '輪子 odometry，4 圈', None)])
    body.append(f'<circle cx="{lx + 13}" cy="100" r="5" fill="#fff" stroke="{ODOM}" stroke-width="2"/>')
    body.append(label(lx + 34, 104, 'where odometry thinks', 'odometry 以為的', 12.5, INK))
    body.append(label(lx + 34, 120, 'each lap ended', '每圈終點', 12.5, INK))
    body.append(label(f.left + f.w / 2, f.top + f.h + 42, 'x (m)', None, 11.5, MUTED, 'middle'))
    body.append(label(f.left - 14, f.top - 14, 'y (m)', None, 11.5, MUTED, 'end'))
    save('puzzle', 880, 492,
         'The 3 by 2 metre field with three beacons at its edges and a marker on the right wall. '
         'The true path is a 1 metre square that returns to the start. Wheel odometry for four laps '
         'starts on the square, then curls further inside and upwards every lap; its lap ends are 8, 18, 33 '
         'and 43 centimetres from the start.', body)


def cloud():
    truth, ends = sim.cloud_runs()
    panels, half, size = 4, 0.25, 170
    k = size / (2 * half)
    body = []
    centre = truth[0, :2]
    inside_counts = []
    for i in range(panels):
        left, top = 20 + i * (size + 20), 34
        body.append(f'<rect x="{left}" y="{top}" width="{size}" height="{size}" fill="#fff" stroke="{GRID}"/>')
        for g in (-0.2, -0.1, 0.1, 0.2):
            body.append(f'<path d="M{left + (g + half) * k:.1f} {top} V{top + size}" stroke="{GRID}"/>')
            body.append(f'<path d="M{left} {top + (g + half) * k:.1f} H{left + size}" stroke="{GRID}"/>')
        pts = ends[:, i]
        P = lambda q: (left + (q[0] - centre[0] + half) * k, top + (half - (q[1] - centre[1])) * k)
        dots = ''.join('M{:.1f} {:.1f}h0'.format(*P(q)) for q in pts)   # one round-capped dot per run
        body.append(f'<path d="{dots}" stroke="{ODOM}" stroke-width="3.2" stroke-linecap="round" opacity=".55"/>')
        cov = np.cov(pts.T)
        vals, vecs = np.linalg.eigh(cov)
        ang = np.degrees(np.arctan2(vecs[1, 1], vecs[0, 1]))
        rx, ry = 2 * np.sqrt(vals[1]) * k, 2 * np.sqrt(vals[0]) * k
        mx, my = P(pts.mean(axis=0))
        body.append(f'<ellipse cx="{mx:.1f}" cy="{my:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({-ang:.1f} {mx:.1f} {my:.1f})"'
                    f' fill="none" stroke="{GLOB}" stroke-width="2.2"/>')
        d = pts - pts.mean(axis=0)
        m2 = np.einsum('ij,jk,ik->i', d, np.linalg.inv(cov), d)
        inside_counts.append(int((m2 <= 4).sum()))
        cx, cy = P(centre)
        body.append(f'<path d="M{cx - 6:.1f} {cy:.1f} H{cx + 6:.1f} M{cx:.1f} {cy - 6:.1f} V{cy + 6:.1f}" stroke="{INK}" stroke-width="2"/>')
        body.append(label(left, top - 10, f'after lap {i + 1}', f'第 {i + 1} 圈後', 13, INK, 'start', 700))
        sd = np.sqrt(np.mean(np.sum(d ** 2, axis=1)))
        body.append(label(left + size, top - 10, f'± {100 * sd:.1f} cm', None, 12, GLOB, 'end', 700))
    y = 34 + size + 22
    body.append(label(20, y, 'Each dot: where one of 300 runs ended, by wheel odometry. The cross: the true end. '
                      'The ellipse: 2 standard deviations.',
                      '每個點：300 次執行中的一次，odometry 算出的終點。十字：真正的終點。橢圓：2 個標準差。', 12, MUTED))
    body.append(label(20, y + 18, 'Every square is 50 × 50 cm, grid lines every 10 cm.',
                      '每個方格是 50 × 50 cm，格線每 10 cm 一條。', 12, MUTED))
    save('cloud', 780, 266,
         'Four panels, after laps 1 to 4. Each shows 300 dots, the end points of 300 odometry runs that differ '
         'only in random wheel slip, around the true end point, with an ellipse drawn at 2 standard deviations. '
         'The cloud and the ellipse grow every lap.', body)
    return inside_counts


def gauss():
    rng = np.random.default_rng(5)
    true_r = np.hypot(*(sim.BEACONS[0] - sim.START[:2]))
    z = np.array([sim.beacon_ranges(np.array(sim.START), rng)[0] for _ in range(2000)])
    mean, sd = z.mean(), z.std()
    left, top, w, h = 50, 20, 680, 180
    lo, hi, bw = true_r - 0.08, true_r + 0.08, 0.005
    edges = np.arange(lo, hi + 1e-9, bw)
    counts, _ = np.histogram(z, edges)
    X = lambda v: left + (v - lo) / (hi - lo) * w
    ymax = counts.max() * 1.15
    Y = lambda c: top + h - c / ymax * h
    body = [f'<rect x="{X(mean - sd):.1f}" y="{top}" width="{X(mean + sd) - X(mean - sd):.1f}" height="{h}" fill="#e3edfb"/>']
    for c, e in zip(counts, edges):
        body.append(f'<rect x="{X(e) + 1:.1f}" y="{Y(c):.1f}" width="{X(e + bw) - X(e) - 2:.1f}" height="{top + h - Y(c):.1f}" fill="#f6edd0" stroke="{SENSOR}"/>')
    xs = np.linspace(lo, hi, 200)
    bell = len(z) * bw / (sd * np.sqrt(2 * np.pi)) * np.exp(-0.5 * ((xs - mean) / sd) ** 2)
    body.append(polyline([(X(a), Y(b)) for a, b in zip(xs, bell)], GLOB, 2.5))
    body.append(f'<path d="M{left} {top + h} H{left + w}" stroke="{INK}"/>')
    for c in range(110, 125, 2):
        body.append(f'<path d="M{X(c / 100):.1f} {top + h} v5" stroke="{INK}"/>')
        body.append(label(X(c / 100), top + h + 18, str(c), None, 11, MUTED, 'middle'))
    body.append(f'<path d="M{X(true_r):.1f} {top} V{top + h}" stroke="{INK}" stroke-width="2" stroke-dasharray="5 4"/>')
    body.append(label(X(true_r) + 6, top + 14, f'true distance {100 * true_r:.1f} cm', f'真正的距離 {100 * true_r:.1f} cm', 12, INK, 'start', 700))
    body.append(label(left + w, top + 60, f'±1 standard deviation: ±{100 * sd:.1f} cm', f'±1 個標準差：±{100 * sd:.1f} cm', 12, GLOB, 'end', 700))
    within1 = np.mean(np.abs(z - mean) <= sd)
    within2 = np.mean(np.abs(z - mean) <= 2 * sd)
    body.append(label(left + w, top + 78, f'{100 * within1:.0f}% of readings inside', f'{100 * within1:.0f}% 的讀數在這裡面', 12, GLOB, 'end'))
    body.append(label(left + w / 2, top + h + 38, 'measured distance to beacon 1 (cm), 2000 readings from the same spot',
                      '量到的信標 1 距離（cm），在同一個位置讀 2000 次', 12, MUTED, 'middle'))
    save('gauss', 760, 266,
         f'A histogram of 2000 distance readings to beacon 1, taken from the same spot. They pile up around the true '
         f'distance, {100 * true_r:.1f} cm, in a bell shape; a Gaussian curve with standard deviation {100 * sd:.1f} cm '
         f'fits them, and {100 * within1:.0f}% of the readings are within one standard deviation.', body)
    print(f'gauss: 2000 readings, mean {100 * mean:.2f} cm (true {100 * true_r:.2f}), standard deviation {100 * sd:.2f} cm,'
          f' within 1 sd {100 * within1:.0f}%, within 2 sd {100 * within2:.0f}%')


def errors():
    r = sim.run(push=True)
    t = np.arange(1, len(r['truth']) + 1) * sim.DT
    left, top, w, h = 56, 34, 620, 220
    T = lambda s: left + s / 90 * w
    E = lambda e: top + h - e / 0.45 * h
    body = []
    for c in range(0, 46, 10):
        body.append(f'<path d="M{left} {E(c / 100):.1f} H{left + w}" stroke="{GRID}"/>')
        body.append(label(left - 8, E(c / 100) + 4, str(c), None, 11, MUTED, 'end'))
    for s in range(0, 91, 10):
        body.append(label(T(s), top + h + 17, str(s), None, 11, MUTED, 'middle'))
    for lap in range(1, 4):
        x = T(lap * 22.4)
        body.append(f'<path d="M{x:.1f} {top} V{top + h}" stroke="{GRID}" stroke-dasharray="3 4"/>')
    for lap in range(4):
        body.append(label(T(lap * 22.4 + 11.2), top + 14, f'lap {lap + 1}', f'第 {lap + 1} 圈', 11, MUTED, 'middle'))
    xp = T(sim.PUSH_STEP * sim.DT)
    body.append(f'<path d="M{xp:.1f} {top + 20} V{top + h}" stroke="{INK}" stroke-width="1.5"/>')
    body.append(label(xp + 5, top + 34, 'pushed 10 cm', '被推了 10 cm', 12, INK, 'start', 700))
    for key, color in (('odom', ODOM), ('local', LOCAL), ('glob', GLOB)):
        e = np.hypot(*(r[key][:, :2] - r['truth'][:, :2]).T)
        body.append(polyline([(T(a), E(b)) for a, b in zip(t[::20], e[::20])], color, 2.2))
    body.append(f'<path d="M{left} {top + h} H{left + w} M{left} {top} V{top + h}" stroke="{INK}"/>')
    body.append(label(left + w / 2, top + h + 36, 'time (s)', '時間（s）', 12, MUTED, 'middle'))
    body.append(label(left - 8, top - 14, 'cm off', '差幾 cm', 12, MUTED, 'end'))
    body += legend(left + w + 20, 74, [(ODOM, 'wheel odometry', '輪子 odometry', None),
                                         (LOCAL, 'EKF: wheels + gyro', 'EKF：輪子 + 陀螺儀', None),
                                         (GLOB, 'EKF: + beacons', 'EKF：+ 信標', None)], 40)
    body.append(label(left + w + 54, 170, '+ camera', '+ 相機', 12.5, INK))
    save('errors', 880, 300,
         'How far each estimate is from the true position over the 90 second run, in centimetres. Wheel odometry '
         'climbs to 35 centimetres. The EKF with wheels and gyro stays within a few centimetres until the robot '
         'is pushed at 47 seconds, then stays about 10 centimetres off. The EKF that also uses beacons and the '
         'camera stays near zero, with a short spike at the push.', body)


def sigma():
    r = sim.run()
    t = np.arange(1, len(r['truth']) + 1) * sim.DT
    left, top, w, h = 56, 34, 560, 180
    T = lambda s: left + s / 90 * w
    S = lambda v: top + h - v / 0.14 * h
    body = []
    for c in range(0, 15, 2):
        body.append(f'<path d="M{left} {S(c / 100):.1f} H{left + w}" stroke="{GRID}"/>')
        body.append(label(left - 8, S(c / 100) + 4, str(c), None, 11, MUTED, 'end'))
    for s in range(0, 91, 10):
        body.append(label(T(s), top + h + 17, str(s), None, 11, MUTED, 'middle'))
    body.append(polyline([(T(a), S(b)) for a, b in zip(t[::20], r['sd_local'][::20])], LOCAL, 2.4))
    body.append(polyline([(T(a), S(b)) for a, b in zip(t[::20], r['sd_glob'][::20])], GLOB, 2.4))
    body.append(f'<path d="M{left} {top + h} H{left + w} M{left} {top} V{top + h}" stroke="{INK}"/>')
    body.append(label(left + w / 2, top + h + 36, 'time (s)', '時間（s）', 12, MUTED, 'middle'))
    body.append(label(left - 8, top - 14, 'cm', None, 12, MUTED, 'end'))
    e = r['sd_local'][-1]
    body.append(label(left + w + 10, S(e) + 4, f'wheels + gyro: {100 * e:.1f} cm', f'輪子 + 陀螺儀：{100 * e:.1f} cm', 12.5, LOCAL, 'start', 700))
    g = r['sd_glob'][-1]
    body.append(label(left + w + 10, S(g) + 4, f'+ beacons + camera: {100 * g:.1f} cm', f'+ 信標 + 相機：{100 * g:.1f} cm', 12.5, GLOB, 'start', 700))
    save('sigma', 860, 266,
         f'How unsure each filter says it is about the position, over the 90 second run. The filter with wheels and '
         f'gyro grows steadily to {100 * e:.0f} centimetres. The filter that also uses beacons and the camera stays '
         f'flat, near {100 * g:.0f} centimetre.', body)
    print(f'sigma: at the end, wheels+gyro {100 * e:.1f} cm, with fixes {100 * g:.1f} cm;'
          f' with fixes, never above {100 * r["sd_glob"][50:].max():.1f} cm after the first second')


def trilateration():
    robot, meas, p = trilat.main()
    f = Field(0, 0, 3, 2, 130, left=40, top=40)
    body = ['<defs><clipPath id="tri-field"><rect x="40" y="40" width="390" height="260"/></clipPath></defs>']
    body += f.frame(ticks=False)
    g = []
    for (bx, by), r in zip(trilat.BEACONS, meas):
        x, y = f.p(bx, by)
        g.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r * f.k:.1f}" fill="none" stroke="{SENSOR}" stroke-width="1.8"/>')
    body.append('<g clip-path="url(#tri-field)">' + ''.join(g) + '</g>')
    for i, (bx, by) in enumerate(trilat.BEACONS):
        x, y = f.p(bx, by)
        body.append(f'<rect x="{x - 7:.0f}" y="{y - 7:.0f}" width="14" height="14" rx="2" fill="#f6edd0" stroke="{SENSOR}" stroke-width="1.5"/>')
        if bx < 1:
            body.append(label(x + 12, y + (-10 if by < 1 else 22), f'beacon {i + 1}: {100 * meas[i]:.1f} cm', f'信標 {i + 1}：{100 * meas[i]:.1f} cm', 11.5, SENSOR))
        else:
            body.append(label(x - 12, y + 26, f'beacon {i + 1}: {100 * meas[i]:.1f} cm', f'信標 {i + 1}：{100 * meas[i]:.1f} cm', 11.5, SENSOR, 'end'))
    x, y = f.p(*robot)
    body.append(f'<rect x="{x - 14:.1f}" y="{y - 14:.1f}" width="28" height="28" fill="none" stroke="{INK}" stroke-dasharray="3 3"/>')
    # zoom: 20 x 20 cm around the robot
    zl, zt, zs, half = 540, 40, 260, 0.10
    k = zs / (2 * half)
    Z = lambda q: (zl + (q[0] - robot[0] + half) * k, zt + (half - (q[1] - robot[1])) * k)
    body.append(f'<path d="M{x + 14:.1f} {y - 14:.1f} L{zl} {zt} M{x + 14:.1f} {y + 14:.1f} L{zl} {zt + zs}" stroke="{GRID}" stroke-width="1.2"/>')
    body.append(f'<defs><clipPath id="tri-zoom"><rect x="{zl}" y="{zt}" width="{zs}" height="{zs}"/></clipPath></defs>')
    body.append(f'<rect x="{zl}" y="{zt}" width="{zs}" height="{zs}" fill="#fff" stroke="{INK}" stroke-dasharray="3 3"/>')
    for gl in (-0.05, 0.05):
        body.append(f'<path d="M{zl + (gl + half) * k:.1f} {zt} V{zt + zs}" stroke="{GRID}"/>')
        body.append(f'<path d="M{zl} {zt + (gl + half) * k:.1f} H{zl + zs}" stroke="{GRID}"/>')
    g = []
    for (bx, by), r in zip(trilat.BEACONS, meas):
        cx, cy = Z((bx, by))
        g.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r * k:.1f}" fill="none" stroke="{SENSOR}" stroke-width="2"/>')
    body.append('<g clip-path="url(#tri-zoom)">' + ''.join(g) + '</g>')
    tx, ty = Z(robot)
    body.append(f'<path d="M{tx - 8:.1f} {ty:.1f} H{tx + 8:.1f} M{tx:.1f} {ty - 8:.1f} V{ty + 8:.1f}" stroke="{INK}" stroke-width="2.4"/>')
    px, py = Z(p)
    body.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="{GLOB}"/>')
    body.append(label(zl, zt + zs + 20, '+ true position', '+ 真正的位置', 12.5, INK, 'start', 700))
    off = 100 * np.hypot(*(p - robot))
    body.append(label(zl + 120, zt + zs + 20, f'● best fit: {off:.1f} cm off', f'● 最符合的點：差 {off:.1f} cm', 12.5, GLOB, 'start', 700))
    body.append(label(zl, zt - 12, 'zoomed in: 20 × 20 cm around the robot', '放大：機器人周圍 20 × 20 cm', 12, MUTED))
    body.append(label(40, zt - 12, 'the field, 3 × 2 m: one circle per measured distance', '場地，3 × 2 m：每個量到的距離畫一個圓', 12, MUTED))
    save('trilat', 860, 334,
         'Left: the field with three beacons and a circle around each, its radius the measured distance. '
         'The three circles nearly meet at the robot. Right, zoomed in to 20 by 20 centimetres: the three arcs '
         'do not cross at one point but form a small triangle; the best-fit point is '
         f'{100 * np.hypot(*(p - robot)):.1f} centimetres from the true position.', body)


def bell_path(X, Y, mean, sd, peak_px, lo, hi):
    xs = np.linspace(lo, hi, 160)
    ys = np.exp(-0.5 * ((xs - mean) / sd) ** 2)
    return [(X(a), Y(b * peak_px)) for a, b in zip(xs, ys)]


def bells():
    """Step 1 of kf1d.py, drawn: the same seed and the same formulas."""
    with contextlib.redirect_stdout(io.StringIO()):
        import kf1d
    rng = np.random.default_rng(10)
    true_x = 0.50 + kf1d.STEP + 0.03 * rng.standard_normal()
    z = true_x + 0.05 * rng.standard_normal()
    x, P = 0.50 + kf1d.STEP, 0.01 ** 2 + kf1d.Q
    K = P / (P + kf1d.R)
    xu, Pu = x + K * (z - x), (1 - K) * P
    left, top, w, h = 40, 40, 680, 170
    lo, hi = 0.55, 0.85
    X = lambda v: left + (v - lo) / (hi - lo) * w
    base = top + h
    Y = lambda px: base - px
    body = [f'<path d="M{left} {base} H{left + w}" stroke="{INK}"/>']
    for c in range(55, 86, 5):
        body.append(f'<path d="M{X(c / 100):.1f} {base} v5" stroke="{INK}"/>')
        body.append(label(X(c / 100), base + 19, str(c), None, 11, MUTED, 'middle'))
    # area under a bell = 1: a narrow bell is tall
    unit = 8.0   # the area under each bell is the same
    for mean, sd, color, dash, width in ((x, np.sqrt(P), GLOB, '7 5', 2.2),
                                         (z, np.sqrt(kf1d.R), SENSOR, None, 2.2), (xu, np.sqrt(Pu), GLOB, None, 3)):
        peak = unit / (sd * np.sqrt(2 * np.pi))
        body.append(polyline(bell_path(X, Y, mean, sd, peak, max(lo, mean - 4 * sd), min(hi, mean + 4 * sd)), color, width, dash))
    body.append(f'<path d="M{X(true_x):.1f} {top - 8} V{base}" stroke="{INK}" stroke-width="1.8" stroke-dasharray="4 3"/>')
    body.append(label(X(true_x), top - 14, f'true: {100 * true_x:.1f}', f'真正：{100 * true_x:.1f}', 12, INK, 'middle', 700))
    body.append(label(left, top - 14, 'start: 50 ± 1, then the wheels say +20', '起點：50 ± 1，接著輪子說 +20', 12, GLOB, 'start'))
    body.append(label(X(x) + 74, base - 62, f'① predict: {100 * x:.1f} ± {100 * np.sqrt(P):.1f}', f'① predict：{100 * x:.1f} ± {100 * np.sqrt(P):.1f}', 12.5, GLOB, 'start', 700))
    body.append(label(X(z) - 30, base - 92, f'② fix: {100 * z:.1f} ± 5', f'② 定位：{100 * z:.1f} ± 5', 12.5, SENSOR, 'end', 700))
    body.append(label(X(xu) + 30, top + 14, f'③ update: {100 * xu:.1f} ± {100 * np.sqrt(Pu):.1f}', f'③ update：{100 * xu:.1f} ± {100 * np.sqrt(Pu):.1f}', 12.5, GLOB, 'start', 700))
    body.append(label(left + w / 2, base + 40, 'position along the line (cm)', '沿著直線的位置（cm）', 12, MUTED, 'middle'))
    save('bells', 760, 262,
         f'Step 1 of the one-dimensional filter as bell curves on a centimetre axis. The start, 50 plus or minus 1, is a '
         f'tall narrow bell (not drawn). Predict moves it 20 centimetres and widens it: {100 * x:.1f} plus or minus {100 * np.sqrt(P):.1f}. '
         f'The beacon fix says {100 * z:.1f} plus or minus 5, a wide bell. The update lands between them, closer to the '
         f'prediction, and is narrower than both: {100 * xu:.1f} plus or minus {100 * np.sqrt(Pu):.1f}. The true position '
         f'is {100 * true_x:.1f}.', body)
    print(f'bells: true {100 * true_x:.1f}, predict {100 * x:.1f} ± {100 * np.sqrt(P):.1f}, fix {100 * z:.1f},'
          f' gain {K:.2f}, update {100 * xu:.1f} ± {100 * np.sqrt(Pu):.1f}')


def ellipses():
    """The real EKF along the first side, with beacon fixes at 2 s and 4 s only."""
    rng = np.random.default_rng(1)
    cmds = sim.true_motion()[:200]
    truth = sim.true_path(cmds)
    wheels, gyros = sim.encoders(cmds, rng), sim.gyro(cmds, rng)
    f = sim.EKF(sim.START)
    f.P[0, 0] = f.P[1, 1] = 0.01 ** 2
    left, top, w = 50, 40, 640
    k = w / 1.0                                   # 1 m of travel across the figure
    Px = lambda x, y: (left + (x - 1.0) * k + 10, top + 50 - (y - 0.6) * k)
    body = [f'<path d="M{Px(1.0, 0.6)[0]:.1f} {Px(1, 0.6)[1]:.1f} H{Px(2.0, 0.6)[0]:.1f}" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 4"/>']
    stamps = []
    for i, ((l, r), wz) in enumerate(zip(wheels, gyros)):
        f.predict(sim.DT)
        f.speed((l + r) / 2 / sim.DT, 0.01)
        f.turn_rate(wz, sim.GYRO_NOISE)
        fix = i in (99, 199)
        if fix:
            before = f.P[:2, :2].copy(), f.s[:2].copy()
            for b, dist in enumerate(sim.beacon_ranges(truth[i], rng)):
                f.beacon(b, dist, sim.RANGE_NOISE)
            stamps.append((i, before, 'before'))
        if i % 25 == 24 or fix:
            stamps.append((i, (f.P[:2, :2].copy(), f.s[:2].copy()), 'fix' if fix else 'pred'))
    sds = []
    for i, (cov, mean), kind in stamps:
        vals, vecs = np.linalg.eigh(cov)
        ang = np.degrees(np.arctan2(vecs[1, 1], vecs[0, 1]))
        rx, ry = 2 * np.sqrt(vals[1]) * k, 2 * np.sqrt(vals[0]) * k
        cx, cy = Px(*mean)
        color = GLOB
        dash = ' stroke-dasharray="4 3"' if kind == 'before' else ''
        width = 2.6 if kind == 'fix' else 1.6
        body.append(f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" transform="rotate({-ang:.1f} {cx:.1f} {cy:.1f})"'
                    f' fill="{"#e3edfb" if kind == "fix" else "none"}" fill-opacity=".7" stroke="{color}" stroke-width="{width}"{dash}/>')
        sds.append((i, kind, 100 * np.sqrt(cov[0, 0]), 100 * np.sqrt(cov[1, 1])))
    for i in (99, 199):
        x, _ = Px(*truth[i, :2])
        body.append(f'<circle cx="{x:.1f}" cy="{top + 100}" r="5" fill="{SENSOR}"/>')
        body.append(label(x, top + 122, 'beacon fix', '信標定位', 12, SENSOR, 'middle', 700))
    x0, y0 = Px(1.0, 0.6)
    body.append(f'<circle cx="{x0:.1f}" cy="{y0:.1f}" r="4" fill="{INK}"/>')
    body.append(label(x0, top + 104, 'start', '起點', 12, INK, 'start'))
    body.append(label(Px(1.08, 0.6)[0], top - 14, 'every 0.5 s, predict only: the ellipse grows, most of all sideways', '每 0.5 s，只有 predict：橢圓變大，橫向變得最多', 12.5, GLOB, 'start', 700))
    body.append(label(left + 10, top + 156, 'dashed: just before a fix · filled: just after · drawn to scale, at 2 standard deviations',
                      '虛線：定位前一刻 · 填色：定位後 · 照實際比例畫，2 個標準差', 12, MUTED))
    sb = Px(1.0, 0.6)[0]
    body.append(f'<path d="M{left + w - 54:.1f} {top + 150} h{0.1 * k:.1f}" stroke="{INK}" stroke-width="2"/>')
    body.append(label(left + w - 54 + 0.05 * k, top + 142, '10 cm', None, 11, INK, 'middle'))
    save('ellipses', 760, 210,
         'The EKF driving the first 1 metre side, its position uncertainty drawn as an ellipse every half second, '
         'at 2 standard deviations. With only wheels and gyro the ellipses grow, mostly sideways. At 2 seconds and '
         '4 seconds a beacon fix arrives: the dashed ellipse just before it shrinks to a small filled one.', body)
    for row in sds:
        print('ellipse step %d %-6s sd x %.2f cm, sd y %.2f cm' % row)


if __name__ == '__main__':
    puzzle()
    inside = cloud()
    print('cloud: points inside the 2-sd ellipse, of 300:', inside)
    gauss()
    errors()
    # sigma()   its figure was cut from the page (2026-12-05 review); kept here to restore it
    trilateration()
    bells()
    ellipses()
    print('wrote out/*.svg')
