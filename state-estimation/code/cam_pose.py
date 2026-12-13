"""cam_pose.py: homography vs solvePnP on a synthetic camera and marker (numpy only).

The dit-course image has numpy (no OpenCV), so we write both methods directly:
  1. Homography H via DLT (SVD) on four planar marker corners, then pose decomposition
     from H ~ K [r1 r2 t].
  2. Iterative PnP (Gauss-Newton minimizing pixel reprojection error), the same objective
     cv2.solvePnP optimizes.
  3. Two failure modes: homography applied to a raised off-plane object, and PnP on a
     small far-away marker.

  python3 cam_pose.py
Seeded so you get the same numbers as the worksheet.
"""
import numpy as np

# Camera intrinsics K (matching Part 3's pinhole example: f = 600 px, 640x480 image)
K = np.array([[600.0, 0.0, 320.0],
              [0.0, 600.0, 240.0],
              [0.0,   0.0,   1.0]])

# 10 cm square marker in its own plane (Z = 0)
S = 0.10
CORNERS_3D = np.array([[-S / 2, -S / 2, 0.0],
                       [ S / 2, -S / 2, 0.0],
                       [ S / 2,  S / 2, 0.0],
                       [-S / 2,  S / 2, 0.0]])


def rot_zyx(yaw, pitch, roll):
    cz, sz = np.cos(yaw), np.sin(yaw)
    cy, sy = np.cos(pitch), np.sin(pitch)
    cx, sx = np.cos(roll), np.sin(roll)
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    return Rz @ Ry @ Rx


def project(pts_3d, R, t):
    cam = (R @ pts_3d.T).T + t
    uv = (K @ cam.T).T
    return uv[:, :2] / uv[:, 2:3]


def homography_dlt(xy_plane, uv_px):
    """Estimate 3x3 homography H mapping (X, Y, 1) -> s (u, v, 1) from >=4 point pairs."""
    rows = []
    for (X, Y), (u, v) in zip(xy_plane, uv_px):
        rows.append([-X, -Y, -1, 0, 0, 0, u * X, u * Y, u])
        rows.append([0, 0, 0, -X, -Y, -1, v * X, v * Y, v])
    _, _, Vt = np.linalg.svd(np.array(rows))
    H = Vt[-1].reshape(3, 3)
    return H / H[2, 2]


def decompose_homography(H):
    """Recover (R, t) from a planar homography H ~ K [r1 r2 t]."""
    M = np.linalg.inv(K) @ H
    scale = 1.0 / np.linalg.norm(M[:, 0])
    if M[2, 2] * scale < 0:
        scale = -scale
    r1 = M[:, 0] * scale
    r2 = M[:, 1] * scale
    t = M[:, 2] * scale
    r3 = np.cross(r1, r2)
    U, _, Vt = np.linalg.svd(np.column_stack([r1, r2, r3]))
    R = U @ Vt
    if np.linalg.det(R) < 0:
        U[:, -1] *= -1
        R = U @ Vt
    return R, t


def exp_so3(w):
    """Rodrigues rotation matrix for a small rotation vector w."""
    th = np.linalg.norm(w)
    if th < 1e-12:
        return np.eye(3)
    k = w / th
    Kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
    return np.eye(3) + np.sin(th) * Kx + (1 - np.cos(th)) * (Kx @ Kx)


def solve_pnp_gn(pts_3d, uv_px, R_init, t_init, iters=12):
    """Gauss-Newton PnP: refine (R, t) to minimize pixel reprojection error."""
    R, t = R_init.copy(), t_init.copy()
    eps = 1e-6
    for _ in range(iters):
        res = (uv_px - project(pts_3d, R, t)).ravel()
        J = np.zeros((len(res), 6))
        for j in range(6):
            dp = np.zeros(6)
            dp[j] = eps
            R_p = R @ exp_so3(dp[:3])
            t_p = t + dp[3:]
            J[:, j] = (project(pts_3d, R_p, t_p).ravel() - project(pts_3d, R, t).ravel()) / eps
        step = np.linalg.lstsq(J, res, rcond=None)[0]
        R = R @ exp_so3(step[:3])
        t = t + step[3:]
        if np.linalg.norm(step) < 1e-9:
            break
    return R, t


def rot_err_deg(R_est, R_true):
    tr = np.clip((np.trace(R_est.T @ R_true) - 1) / 2, -1.0, 1.0)
    return np.degrees(np.arccos(tr))


def main():
    rng = np.random.default_rng(3)
    R_true = rot_zyx(np.radians(8.0), np.radians(22.0), np.radians(-10.0))
    t_true = np.array([0.12, -0.05, 1.20])

    uv_exact = project(CORNERS_3D, R_true, t_true)
    uv_noisy = uv_exact + 0.5 * rng.standard_normal(uv_exact.shape)

    # 1. Exact pixels: both recover the exact 6-DoF pose
    H0 = homography_dlt(CORNERS_3D[:, :2], uv_exact)
    R_h0, t_h0 = decompose_homography(H0)
    R_p0, t_p0 = solve_pnp_gn(CORNERS_3D, uv_exact, R_h0, t_h0)
    print('=== 10 cm marker at Z = 1.20 m (exact pixels) ===')
    print(f'true t:          ({t_true[0]:+.3f}, {t_true[1]:+.3f}, {t_true[2]:+.3f}) m')
    print(f'homography->R,t: ({t_h0[0]:+.3f}, {t_h0[1]:+.3f}, {t_h0[2]:+.3f}) m'
          f' | err {100 * np.linalg.norm(t_h0 - t_true):.3f} cm, {rot_err_deg(R_h0, R_true):.3f}°')
    print(f'iterative PnP:   ({t_p0[0]:+.3f}, {t_p0[1]:+.3f}, {t_p0[2]:+.3f}) m'
          f' | err {100 * np.linalg.norm(t_p0 - t_true):.3f} cm, {rot_err_deg(R_p0, R_true):.3f}°')

    # 2. Realistic 0.5 px corner noise (at 1.20 m vs far away at 3.00 m)
    print('\n=== With 0.5 px corner noise: near (1.20 m) vs far (3.00 m) ===')
    for label_txt, t_test in [('near, Z = 1.20 m', t_true),
                              ('far,  Z = 3.00 m', np.array([0.12, -0.05, 3.00]))]:
        uv_ex = project(CORNERS_3D, R_true, t_test)
        px_w = np.linalg.norm(uv_ex[1] - uv_ex[0])
        h_pos, h_rot, p_pos, p_rot = [], [], [], []
        for _ in range(200):
            uv_n = uv_ex + 0.5 * rng.standard_normal(uv_ex.shape)
            H = homography_dlt(CORNERS_3D[:, :2], uv_n)
            Rh, th = decompose_homography(H)
            Rp, tp = solve_pnp_gn(CORNERS_3D, uv_n, Rh, th)
            h_pos.append(100 * np.linalg.norm(th - t_test))
            h_rot.append(rot_err_deg(Rh, R_true))
            p_pos.append(100 * np.linalg.norm(tp - t_test))
            p_rot.append(rot_err_deg(Rp, R_true))
        print(f'{label_txt} (marker ~{px_w:4.1f} px wide, 200 trials):')
        print(f'  H decomp: median {np.median(h_pos):4.1f} cm, {np.median(h_rot):4.1f}°'
              f' (90th pct {np.percentile(h_rot, 90):4.1f}°)')
        print(f'  PnP (GN): median {np.median(p_pos):4.1f} cm, {np.median(p_rot):4.1f}°'
              f' (90th pct {np.percentile(p_rot, 90):4.1f}°)')

    # 3. Homography failure: overhead/angled camera looking at the floor (Z = 0)
    # Camera mounted at (0.0, 0.0, 1.50 m) looking down at 45 deg toward +Y
    print('\n=== Failure of homography off the floor plane ===')
    # World: X right, Y forward, Z up. Camera at (0, 0, 1.50) tilted 45 deg down from horizontal.
    c_cam = np.array([0.0, 0.0, 1.50])
    # Camera axes in world: x_c = +X, z_c = (0, cos45, -sin45), y_c = z_c x x_c = (0, -sin45, -cos45)
    a = np.radians(45.0)
    R_wc = np.array([[1.0, 0.0, 0.0],
                     [0.0, -np.sin(a), -np.cos(a)],
                     [0.0,  np.cos(a), -np.sin(a)]])
    t_wc = -R_wc @ c_cam
    floor_cal = np.array([[-0.5, 1.0, 0.0], [0.5, 1.0, 0.0], [0.5, 2.2, 0.0], [-0.5, 2.2, 0.0]])
    H_floor = homography_dlt(floor_cal[:, :2], project(floor_cal, R_wc, t_wc))
    H_inv = np.linalg.inv(H_floor)
    for name, pt in [('on floor (Z = 0.00 m)', np.array([0.20, 1.50, 0.00])),
                     ('raised   (Z = 0.20 m)', np.array([0.20, 1.50, 0.20]))]:
        uv = project(pt[None, :], R_wc, t_wc)[0]
        p_h = H_inv @ np.array([uv[0], uv[1], 1.0])
        xy_est = p_h[:2] / p_h[2]
        err_cm = 100 * np.linalg.norm(xy_est - pt[:2])
        print(f'  {name}: true XY ({pt[0]:.2f}, {pt[1]:.2f}) -> H^-1 says ({xy_est[0]:.2f}, {xy_est[1]:.2f}), {err_cm:.1f} cm off')


if __name__ == '__main__':
    main()
