"""fit.py: fit polynomials of every degree to 12 noisy points, and watch them overfit.

  python3 fit.py           training, validation and test error for degrees 0 to 11
  python3 fit.py --bv      bias and variance, from 1000 training sets
  python3 fit.py --weights the fitted weights of degree 3 and degree 11
  python3 fit.py --grad    the gradient of the loss for a straight line, checked by nudging each weight

The data is seeded, so you get the same numbers as the worksheet.
"""
import sys
import numpy as np

SIGMA = 0.25          # noise on every measurement
N_TRAIN = 12          # training points
N_VAL = 12            # validation points
N_TEST = 1000         # test points: "new data"
MAX_DEGREE = 11       # with 12 points, degree 11 can pass through every one
X_MAX = 1.5           # the data spans x = -1.5 ... 1.5
SEED = 5


def truth(x):
    """The curve behind the data. The model never sees this, only noisy samples of it."""
    return np.sin(2 * x) + 0.4 * x


def sample(n, rng, spread=False):
    """n noisy measurements. spread=True: x evenly spread over the range, each moved a little at random."""
    if spread:
        jitter = rng.uniform(-0.05, 0.05, n) * X_MAX
        x = np.clip(np.linspace(-X_MAX, X_MAX, n) + jitter, -X_MAX, X_MAX)
    else:
        x = rng.uniform(-X_MAX, X_MAX, n)
    return x, truth(x) + rng.normal(0, SIGMA, n)


def data():
    rng = np.random.default_rng(SEED)
    return sample(N_TRAIN, rng, True), sample(N_VAL, rng), sample(N_TEST, rng)


def features(x, degree):
    """One column per power of x: 1, x, x², ..., x^degree."""
    return np.stack([x ** k for k in range(degree + 1)], axis=1)


def fit(x, y, degree):
    """Least squares: solve the normal equations  XᵀX w = Xᵀy."""
    X = features(x, degree)
    return np.linalg.solve(X.T @ X, X.T @ y)


def predict(w, x):
    return features(x, len(w) - 1) @ w


def mse(w, x, y):
    """Mean squared error: the average of (prediction - y)²."""
    return np.mean((predict(w, x) - y) ** 2)


def gradient(w, x, y):
    """The gradient of the loss: one partial derivative per weight, (2/n) Xᵀ(Xw - y)."""
    X = features(x, len(w) - 1)
    return 2 / len(x) * X.T @ (X @ w - y)


def errors():
    (xt, yt), (xv, yv), (xs, ys) = data()
    rows = []
    for d in range(MAX_DEGREE + 1):
        w = fit(xt, yt, d)
        rows.append((d, mse(w, xt, yt), mse(w, xv, yv), mse(w, xs, ys)))
    return rows


def bias_variance(degree, runs=1000, seed=1):
    """Refit `degree` on `runs` fresh training sets; split the test error into bias², variance, noise."""
    rng = np.random.default_rng(seed)
    xs = np.linspace(-X_MAX, X_MAX, 201)
    preds = np.empty((runs, len(xs)))
    for r in range(runs):
        x, y = sample(N_TRAIN, rng, True)
        preds[r] = predict(fit(x, y, degree), xs)
    mean = preds.mean(axis=0)
    bias2 = np.mean((mean - truth(xs)) ** 2)
    var = np.mean(preds.var(axis=0))
    # measured directly: new noisy y at every test x, compared with every fit
    ys = truth(xs) + rng.normal(0, SIGMA, preds.shape)
    measured = np.mean((preds - ys) ** 2)
    return xs, preds, bias2, var, measured


def check_gradient():
    """For a straight line (w0, w1): the gradient from the formula, and from nudging each weight by h."""
    (xt, yt), _, _ = data()
    h = 1e-6
    print('straight line, w = (w0, w1); loss L and its gradient on the 12 training points')
    for w in (np.array([0.0, 0.0]), np.array([-1.0, 1.6]), np.array([0.8, 1.6]), fit(xt, yt, 1)):
        g = gradient(w, xt, yt)
        nudged = [(mse(w + h * e, xt, yt) - mse(w - h * e, xt, yt)) / (2 * h) for e in np.eye(2)]
        print(f'w = ({w[0]:6.3f}, {w[1]:6.3f})   L = {mse(w, xt, yt):.4f}   '
              f'gradient ({g[0]:7.4f}, {g[1]:7.4f})   by nudging ({nudged[0]:7.4f}, {nudged[1]:7.4f})')


def main():
    if '--grad' in sys.argv:
        check_gradient()
        return
    if '--weights' in sys.argv:
        (xt, yt), _, _ = data()
        np.set_printoptions(precision=1, suppress=True, linewidth=100)
        for d in (3, 11):
            print(f'degree {d:2d}: w =', fit(xt, yt, d))
        return
    if '--bv' in sys.argv:
        print(f'1000 training sets of {N_TRAIN} points each; noise sigma² = {SIGMA ** 2:.4f}')
        print('degree   bias²     variance   bias²+var+noise   test error measured')
        for d in (1, 3, 10):
            _, _, b, v, m = bias_variance(d)
            print(f'{d:6d}   {b:7.4f}   {v:8.4f}   {b + v + SIGMA ** 2:15.4f}   {m:19.4f}')
        return
    print(f'{N_TRAIN} training points, {N_VAL} validation points, {N_TEST} test points')
    print('degree   train error   validation error   test error')
    for d, tr, va, te in errors():
        print(f'{d:6d}   {tr:11.4f}   {va:16.4f}   {te:10.4f}')


if __name__ == '__main__':
    main()
