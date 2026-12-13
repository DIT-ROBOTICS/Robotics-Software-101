"""beacon_assoc.py: 2D LiDAR beacon data association, geometry check, and pose fix.

A 2D LiDAR sees passive posts at the field edge as small blobs, giving each blob's
range and bearing in the robot's frame. Other robots show up as blobs too.
Pipeline:
  1. Predict where each known beacon should appear from the filter's pose (x, y, theta).
  2. Gate each blob with the Mahalanobis distance d_M^2 = y^T S^-1 y (S = H P H^T + R).
  3. Check that pairwise distances between accepted blobs match the known beacon triangle.
  4. Solve (x, y) by trilateration (and show the 2-beacon fallback), then theta from bearings.

  python3 beacon_assoc.py
Seeded so you get the same numbers as the worksheet.
"""
import numpy as np

BEACONS = np.array([[0.0, 0.0], [0.0, 2.0], [3.0, 1.0]])   # known posts in map frame (m)
SIGMA_R, SIGMA_PHI = 0.02, np.radians(0.5)                 # 2D LiDAR noise: 2 cm, 0.5 deg
R_MEAS = np.diag([SIGMA_R ** 2, SIGMA_PHI ** 2])
GATE_CHI2 = 9.21                                           # 99% chi-square gate for 2 DoF


def wrap(a):
    return (a + np.pi) % (2 * np.pi) - np.pi


def predict_beacon(pose, beacon):
    """Expected (range, bearing) in robot frame, and its 2x3 Jacobian H."""
    x, y, th = pose
    dx, dy = beacon[0] - x, beacon[1] - y
    q = dx * dx + dy * dy
    r = np.sqrt(q)
    phi = wrap(np.arctan2(dy, dx) - th)
    H = np.array([[-dx / r, -dy / r, 0.0],
                  [dy / q, -dx / q, -1.0]])
    return np.array([r, phi]), H


def trilaterate(beacons, ranges, guess):
    """Least-squares position from ranges to matched beacons."""
    p = np.array(guess, dtype=float)
    for _ in range(6):
        d = p - beacons
        expect = np.hypot(*d.T)
        J = d / expect[:, None]
        p = p + np.linalg.lstsq(J, ranges - expect, rcond=None)[0]
    return p


def two_beacon_candidates(b1, r1, b2, r2):
    """Two intersection points of two circles."""
    d_vec = b2 - b1
    d = np.hypot(*d_vec)
    a = (r1 ** 2 - r2 ** 2 + d ** 2) / (2 * d)
    h = np.sqrt(max(0.0, r1 ** 2 - a ** 2))
    mid = b1 + a * d_vec / d
    perp = np.array([-d_vec[1], d_vec[0]]) / d
    return mid + h * perp, mid - h * perp


def main():
    rng = np.random.default_rng(12)
    true_pose = np.array([1.20, 0.80, np.radians(25.0)])
    # Filter's current prediction (slightly off) and covariance P
    pred_pose = np.array([1.15, 0.84, np.radians(22.5)])
    P = np.diag([0.06 ** 2, 0.06 ** 2, np.radians(3.0) ** 2])

    # Simulated 2D LiDAR blobs: 3 beacons + 1 rival robot at (2.05, 1.15) + 1 stray edge object at (0.35, 1.55)
    objects = [
        ('post', BEACONS[0]),
        ('rival', np.array([2.05, 1.15])),
        ('post', BEACONS[1]),
        ('stray', np.array([0.35, 1.55])),
        ('post', BEACONS[2]),
    ]
    blobs = []
    for _, pt in objects:
        z_true, _ = predict_beacon(true_pose, pt)
        z = np.array([z_true[0] + SIGMA_R * rng.standard_normal(),
                      wrap(z_true[1] + SIGMA_PHI * rng.standard_normal())])
        blobs.append(z)

    print('blob   range     bearing    best beacon   d_M^2    status')
    matched = {}
    for idx, z in enumerate(blobs):
        best_b, best_d2 = None, np.inf
        for bi, b_xy in enumerate(BEACONS):
            z_hat, H = predict_beacon(pred_pose, b_xy)
            S = H @ P @ H.T + R_MEAS
            y = np.array([z[0] - z_hat[0], wrap(z[1] - z_hat[1])])
            d2 = float(y @ np.linalg.inv(S) @ y)
            if d2 < best_d2:
                best_d2, best_b = d2, bi
        ok = best_d2 < GATE_CHI2
        status = f'ACCEPT -> beacon {best_b + 1}' if ok else 'REJECT (outside gate)'
        if ok:
            matched[best_b] = z
        print(f'  {idx + 1}    {z[0]:5.3f} m   {np.degrees(z[1]):+6.1f}°   beacon {best_b + 1}'
              f'      {best_d2:6.2f}   {status}')

    # Geometry check: pairwise distances between accepted blobs in LiDAR frame
    pts_lidar = {bi: np.array([z[0] * np.cos(z[1]), z[0] * np.sin(z[1])]) for bi, z in matched.items()}
    print('\ngeometry check (pairwise distances between accepted blobs):')
    geom_ok = True
    for i, j in ((0, 1), (0, 2), (1, 2)):
        d_meas = np.hypot(*(pts_lidar[i] - pts_lidar[j]))
        d_known = np.hypot(*(BEACONS[i] - BEACONS[j]))
        diff = abs(d_meas - d_known)
        geom_ok &= diff < 0.08
        print(f'  beacon {i + 1}-{j + 1}: measured {d_meas:.3f} m, known {d_known:.3f} m (diff {100 * diff:.1f} cm)')
    print('  geometry check:', 'PASS' if geom_ok else 'FAIL')

    # Solve (x, y) by trilateration, then heading theta from bearings
    ranges = np.array([matched[i][0] for i in range(3)])
    bearings = np.array([matched[i][1] for i in range(3)])
    xy = trilaterate(BEACONS, ranges, pred_pose[:2])
    th_each = [wrap(np.arctan2(BEACONS[i, 1] - xy[1], BEACONS[i, 0] - xy[0]) - bearings[i]) for i in range(3)]
    th = np.arctan2(np.mean(np.sin(th_each)), np.mean(np.cos(th_each)))
    pos_err = 100 * np.hypot(*(xy - true_pose[:2]))
    hdg_err = np.degrees(wrap(th - true_pose[2]))
    print(f'\n3-beacon fix: ({xy[0]:.3f}, {xy[1]:.3f}), {np.degrees(th):.2f}°'
          f'  [true: ({true_pose[0]:.3f}, {true_pose[1]:.3f}), {np.degrees(true_pose[2]):.2f}°]')
    print(f'error: {pos_err:.1f} cm, {hdg_err:+.2f}°')

    # 2-beacon fallback (suppose beacon 3 is occluded by the rival robot)
    c1, c2 = two_beacon_candidates(BEACONS[0], ranges[0], BEACONS[1], ranges[1])
    pick = c1 if np.hypot(*(c1 - pred_pose[:2])) < np.hypot(*(c2 - pred_pose[:2])) else c2
    print(f'\n2-beacon fallback (beacon 3 blocked): candidates ({c1[0]:.2f}, {c1[1]:.2f})'
          f' and ({c2[0]:.2f}, {c2[1]:.2f})')
    print(f'prediction picks ({pick[0]:.3f}, {pick[1]:.3f}), {100 * np.hypot(*(pick - true_pose[:2])):.1f} cm off')


if __name__ == '__main__':
    main()
