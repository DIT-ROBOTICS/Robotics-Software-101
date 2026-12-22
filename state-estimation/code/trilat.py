"""trilat.py: where is the robot, from its distances to three beacons?

Each distance says "the robot is somewhere on this circle around the beacon". Three circles
meet in one point, except that every distance is a little wrong, so they don't quite meet.
We take the point that fits all three best (least squares), like a GPS receiver does.

  python3 trilat.py
The random numbers are seeded, so you get the same numbers we got.
"""
import numpy as np

BEACONS = np.array([[0.0, 0.0], [0.0, 2.0], [3.0, 1.0]])    # the field in the worksheet
NOISE = 0.02                                                # each distance: about 2 cm off


def locate(ranges, guess=(1.5, 1.0)):
    """Start from a guess; move it until its distances match the measured ones (5 rounds)."""
    p = np.array(guess)
    for _ in range(5):
        d = p - BEACONS
        expect = np.hypot(*d.T)               # distances from the guess to each beacon
        J = d / expect[:, None]               # how each distance changes when p moves
        p = p + np.linalg.lstsq(J, ranges - expect, rcond=None)[0]
    return p


def main():
    rng = np.random.default_rng(4)
    robot = np.array([1.00, 0.60])
    true_r = np.hypot(*(BEACONS - robot).T)
    meas = true_r + NOISE * rng.standard_normal(3)
    p = locate(meas)
    print('beacon     true distance  measured')
    for b, t, m in zip(BEACONS, true_r, meas):
        print(f'({b[0]:.0f}, {b[1]:.0f})     {t:.3f} m        {m:.3f} m')
    print(f'robot really at ({robot[0]:.3f}, {robot[1]:.3f}); trilateration says ({p[0]:.3f}, {p[1]:.3f}),'
          f' {100 * np.hypot(*(p - robot)):.1f} cm off')

    errs = [np.hypot(*(locate(true_r + NOISE * rng.standard_normal(3)) - robot)) for _ in range(1000)]
    print(f'1000 fixes at the same spot: typically {100 * np.sqrt(np.mean(np.square(errs))):.1f} cm off,'
          f' worst {100 * max(errs):.1f} cm')
    return robot, meas, p


if __name__ == '__main__':
    main()
