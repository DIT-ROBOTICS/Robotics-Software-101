"""kf1d.py: a Kalman filter in one dimension.

The robot drives along a straight line. Each step its wheels report "moved 20 cm", but really
it moved 20 cm give or take about 3 cm. After each step a beacon fix says where it is, give or
take about 5 cm. The filter keeps two numbers: its best guess x, and its variance P (how unsure
it is; the standard deviation is the square root of P).

  python3 kf1d.py          8 steps, printed in cm
  python3 kf1d.py --many   the same 8 steps, 1000 times: how far off each one usually ends
The random numbers are seeded, so you get the same numbers we got.
"""
import sys
import numpy as np

STEP = 0.20            # the wheels say: moved 20 cm
Q = 0.03 ** 2          # how wrong one step can be: about 3 cm (a variance, in m²)
R = 0.05 ** 2          # how wrong one fix can be: about 5 cm
rng = np.random.default_rng(10)

true_x = 0.50
x, P = 0.50, 0.01 ** 2         # at the start we know where we are, to 1 cm
x_odo, P_odo = x, P            # the same robot, trusting its wheels only

cm = lambda v: f'{100 * v:5.1f}'                      # metres, printed in cm
print('step  true | predict      | fix   gain | update       | wheels only')
for k in range(1, 9):
    true_x += STEP + 0.03 * rng.standard_normal()     # where the robot really went
    z = true_x + 0.05 * rng.standard_normal()         # what the beacon fix says

    x, P = x + STEP, P + Q                            # predict: move, and grow
    x_odo, P_odo = x_odo + STEP, P_odo + Q
    pred, pred_sd = x, np.sqrt(P)

    K = P / (P + R)                                   # gain: how much to trust the fix
    x = x + K * (z - x)                               # update: move toward the fix
    P = (1 - K) * P                                   # and shrink

    print(f'{k:>4} {cm(true_x)} | {cm(pred)} ± {cm(pred_sd).strip():>3} | {cm(z)} {K:4.2f} '
          f'| {cm(x)} ± {cm(np.sqrt(P)).strip():>3} | {cm(x_odo)} ± {cm(np.sqrt(P_odo)).strip()}')


if '--many' in sys.argv:                              # 1000 more runs, nothing printed per step
    end_odo, end_kf = [], []
    for seed in range(1000):
        g = np.random.default_rng(1000 + seed)
        t, x, P = 0.50, 0.50, 0.01 ** 2
        for k in range(8):
            t += STEP + 0.03 * g.standard_normal()
            z = t + 0.05 * g.standard_normal()
            x, P = x + STEP, P + Q
            K = P / (P + R)
            x, P = x + K * (z - x), (1 - K) * P
        end_odo.append(0.50 + 8 * STEP - t)
        end_kf.append(x - t)
    rms = lambda e: 100 * np.sqrt(np.mean(np.square(e)))
    print(f'1000 runs, error after step 8: wheels only {rms(end_odo):.1f} cm, '
          f'filter {rms(end_kf):.1f} cm (root mean square)')
