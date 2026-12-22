"""kmeans.py: group 150 unlabelled points into k = 3 clusters.

  python3 kmeans.py

Two steps, repeated until nothing changes:
  assign  every point to its nearest centre
  update  move every centre to the mean of its points
"""
import numpy as np

K = 3
SEED = 11


def data():
    """150 points around three spots. k-means is never told which spot a point came from."""
    rng = np.random.default_rng(0)
    spots = np.array([[-1.0, 0.6], [1.0, 1.0], [0.3, -0.9]])
    return np.concatenate([s + 0.35 * rng.standard_normal((50, 2)) for s in spots])


def kmeans(x, k=K, seed=SEED):
    rng = np.random.default_rng(seed)
    centres = x[rng.choice(len(x), k, replace=False)]          # start: k points picked at random
    history = []
    while True:
        dist = np.linalg.norm(x[:, None, :] - centres[None, :, :], axis=2)
        assign = dist.argmin(axis=1)                              # assign: nearest centre
        cost = np.mean(dist[np.arange(len(x)), assign] ** 2)
        history.append((centres.copy(), assign, cost))
        new = np.array([x[assign == j].mean(axis=0) for j in range(k)])   # update: the mean
        if np.allclose(new, centres):
            return history
        centres = new


def main():
    x = data()
    history = kmeans(x)
    print(f'{len(x)} points, k = {K}')
    print('step   cost     points per cluster')
    for i, (_, assign, cost) in enumerate(history):
        print(f'{i:4d}   {cost:6.4f}   {np.bincount(assign, minlength=K)}')
    print('cost: the mean squared distance from each point to its own centre')
    print('final centres:', np.round(history[-1][0], 2).tolist())


if __name__ == '__main__':
    main()
