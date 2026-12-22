"""models.py: a model is a distribution over data. Maximum likelihood, MAP, and a latent variable.

  python3 models.py            everything below, in order
  python3 models.py --coin     7 heads in 10 throws: the likelihood of each coin, and its peak
  python3 models.py --map      Part 1's degree-11 fit: maximum likelihood vs MAP (a Gaussian prior)
  python3 models.py --mix      two bumps, one hidden choice: a mixture of two Gaussians, fitted by EM

Seeded, so you get the same numbers as the worksheet.
"""
import sys
import numpy as np
import fit

# --- Maximum likelihood on a coin ------------------------------------------------------------
HEADS, THROWS = 7, 10


def coin_likelihood(theta):
    """p(data | theta) for one particular sequence with HEADS heads in THROWS throws."""
    return theta ** HEADS * (1 - theta) ** (THROWS - HEADS)


def coin():
    th = np.linspace(0.001, 0.999, 999)
    L = coin_likelihood(th)
    print(f'{HEADS} heads in {THROWS} throws; theta = the chance of heads')
    for t in (0.3, 0.5, 0.7, 0.9):
        print(f'  theta {t:.1f}: likelihood {coin_likelihood(t):.6f}   negative log-likelihood {-np.log(coin_likelihood(t)):.3f}')
    print(f'the likelihood peaks at theta = {th[L.argmax()]:.3f} (heads / throws = {HEADS / THROWS})')


# --- ML vs MAP: Part 1's degree-11 polynomial --------------------------------------------------
DEGREE = 11
LAMBDAS = 10.0 ** np.arange(-8, 1.01, 0.25)   # candidate strengths of the prior, tried on validation


def fit_map(x, y, degree, lam):
    """MAP with a Gaussian prior on every weight: minimize MSE + lam * |w|².
    Setting the gradient to zero: (XᵀX/n + lam I) w = Xᵀy/n."""
    X = fit.features(x, degree)
    n = len(x)
    return np.linalg.solve(X.T @ X / n + lam * np.eye(degree + 1), X.T @ y / n)


def best_lambda():
    (xt, yt), (xv, yv), _ = fit.data()
    errs = [fit.mse(fit_map(xt, yt, DEGREE, lam), xv, yv) for lam in LAMBDAS]
    return LAMBDAS[int(np.argmin(errs))]


# --- 2-weight weight-space demo for ML vs MAP ----------------------------------------------------
MAP2D_W_TRUE = np.array([1.5, 1.3])
MAP2D_SIGMA = 1.0
MAP2D_TAU = 0.55
MAP2D_SEED = 12


def map_2d(n):
    """Fit a 2-weight line y = w0 + w1 x on n noisy points by ML and by MAP (prior w ~ N(0, tau^2 I))."""
    rng = np.random.default_rng(MAP2D_SEED)
    x_all = rng.uniform(-0.2, 1.4, max(n, 50))
    y_all = MAP2D_W_TRUE[0] + MAP2D_W_TRUE[1] * x_all + rng.normal(0.0, MAP2D_SIGMA, max(n, 50))
    x, y = x_all[:n], y_all[:n]
    X = np.column_stack([np.ones(n), x])
    A_lik = (X.T @ X) / (MAP2D_SIGMA ** 2)
    b_lik = (X.T @ y) / (MAP2D_SIGMA ** 2)
    w_ml = np.linalg.solve(A_lik, b_lik)
    w_map = np.linalg.solve(A_lik + np.eye(2) / (MAP2D_TAU ** 2), b_lik)
    return A_lik, w_ml, w_map


def map_vs_ml():
    print(f'2-weight line y = w0 + w1 x (sigma = {MAP2D_SIGMA}, prior w ~ N(0, {MAP2D_TAU}^2 I)):')
    for n in (5, 50):
        _, w_ml, w_map = map_2d(n)
        print(f'  n = {n:2d}: ML = ({w_ml[0]:.2f}, {w_ml[1]:.2f})  ->  MAP = ({w_map[0]:.2f}, {w_map[1]:.2f})'
              f'   (||w||: {np.linalg.norm(w_ml):.2f} -> {np.linalg.norm(w_map):.2f})')
    print()
    (xt, yt), (xv, yv), (xs, ys) = fit.data()
    lam = best_lambda()
    w_ml, w_map = fit.fit(xt, yt, DEGREE), fit_map(xt, yt, DEGREE, lam)
    tau = np.sqrt(fit.SIGMA ** 2 / (len(xt) * lam))
    print(f'degree {DEGREE} on {len(xt)} points; the prior strength lambda is chosen on the validation set')
    print(f'lambda = {lam:.2e}, i.e. a prior w ~ N(0, tau²) with tau = {tau:.2f}  (lambda = sigma² / (n tau²))')
    print('          train error   validation error   test error   largest |weight|')
    for name, w in (('ML', w_ml), ('MAP', w_map)):
        print(f'  {name:4s}    {fit.mse(w, xt, yt):9.4f}   {fit.mse(w, xv, yv):16.4f}   {fit.mse(w, xs, ys):10.4f}'
              f'   {np.abs(w).max():14.2f}')


# --- A latent variable: a mixture of two Gaussians, fitted by EM ------------------------------
TRUE_W, TRUE_MU, TRUE_S = np.array([0.4, 0.6]), np.array([-2.0, 2.0]), np.array([0.7, 0.7])
N_MIX = 300


def mix_data():
    rng = np.random.default_rng(7)
    z = (rng.random(N_MIX) < TRUE_W[1]).astype(int)    # the hidden choice: which bump
    return rng.normal(TRUE_MU[z], TRUE_S[z]), z


def gauss(x, mu, s):
    return np.exp(-(x - mu) ** 2 / (2 * s ** 2)) / (np.sqrt(2 * np.pi) * s)


def responsibilities(x, w, mu, s):
    """p(z = k | x) for every point and bump: Bayes, with prior w_k and likelihood N(x; mu_k, s_k²)."""
    joint = w[None, :] * gauss(x[:, None], mu[None, :], s[None, :])
    return joint / joint.sum(axis=1, keepdims=True), np.log(joint.sum(axis=1)).sum()


def em(x, max_steps=500, tol=1e-8):
    w, mu, s = np.array([0.5, 0.5]), np.array([-1.0, 1.0]), np.array([1.5, 1.5])   # a rough start
    history = []
    for _ in range(max_steps):
        r, loglik = responsibilities(x, w, mu, s)          # E: soft-assign every point
        history.append((w.copy(), mu.copy(), s.copy(), loglik))
        nk = r.sum(axis=0)                                  # M: refit each bump to its share
        w = nk / len(x)
        mu = (r * x[:, None]).sum(axis=0) / nk
        s = np.sqrt((r * (x[:, None] - mu) ** 2).sum(axis=0) / nk)
        if len(history) > 1 and history[-1][3] - history[-2][3] < tol:
            break
    history.append((w, mu, s, responsibilities(x, w, mu, s)[1]))
    return history


def mixture():
    x, z = mix_data()
    hist = em(x)
    print(f'{N_MIX} points from two bumps (true weights {TRUE_W}, means {TRUE_MU}, widths {TRUE_S}); '
          f'{int(z.sum())} came from the right bump, but the fit never sees z')
    for k in (0, 1, 2, 3, 5, len(hist) - 1):
        w, mu, s, ll = hist[k]
        print(f'  EM step {k:2d}: log-likelihood {ll:9.2f}   weights {np.round(w, 3)}   means {np.round(mu, 3)}'
              f'   widths {np.round(s, 3)}')
    w, mu, s, _ = hist[-1]
    for x0 in (-2.0, 0.0, 0.5, 2.0):
        r, _ = responsibilities(np.array([x0]), w, mu, s)
        print(f'  p(right bump | x = {x0:+.1f}) = {r[0, 1]:.3f}')


def main():
    parts = {'--coin': coin, '--map': map_vs_ml, '--mix': mixture}
    chosen = [f for flag, f in parts.items() if flag in sys.argv] or list(parts.values())
    for k, f in enumerate(chosen):
        if k:
            print()
        f()


if __name__ == '__main__':
    main()
