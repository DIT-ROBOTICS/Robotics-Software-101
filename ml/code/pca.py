"""pca.py: two numbers that mostly say one thing. PCA finds the one thing.

  python3 pca.py

The data: height and arm span of 200 made-up people. In most people the two are close:
tall people have long arms. So the two numbers mostly say "how big", plus a little
"arms longer or shorter than the height", plus measuring noise.
"""
import numpy as np


def data():
    rng = np.random.default_rng(2)
    size = rng.normal(170, 9, 200)           # overall size, cm
    diff = rng.normal(0, 2.5, 200)           # half of (arm span - height), cm
    height = size - diff + rng.normal(0, 0.5, 200)
    span = size + diff + rng.normal(0, 0.5, 200)
    return np.stack([height, span], axis=1)


def pca(x):
    """Directions of the data, largest spread first, and the variance along each."""
    mean = x.mean(axis=0)
    cov = np.cov((x - mean).T)
    var, vec = np.linalg.eigh(cov)           # eigh: for symmetric matrices, ascending order
    order = var.argsort()[::-1]
    var, vec = var[order], vec[:, order]
    vec = vec * np.sign(vec[-1])             # a direction and its opposite are the same: pick arm span going up
    return mean, var, vec


def main():
    x = data()
    mean, var, vec = pca(x)
    print(f'{len(x)} people, (height, arm span), mean {np.round(mean, 1).tolist()} cm')
    for i in range(2):
        print(f'component {i + 1}: direction {np.round(vec[:, i], 3).tolist()}, variance {var[i]:.1f} cm², '
              f'{100 * var[i] / var.sum():.1f}% of the total')
    z = (x - mean) @ vec[:, 0]               # one number per person instead of two
    back = mean + np.outer(z, vec[:, 0])     # rebuild both from that one number
    err = np.sqrt(np.mean(np.sum((x - back) ** 2, axis=1)))
    print(f'keep only component 1: one number per person, rebuilt with RMS error {err:.1f} cm')


if __name__ == '__main__':
    main()
