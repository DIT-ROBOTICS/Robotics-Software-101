"""prob.py: the probability and information that deep learning speaks, checked with numbers.

  python3 prob.py            everything below, in order
  python3 prob.py --gauss    Part 1's noise is a Gaussian: how often within 1 and 2 sigma
  python3 prob.py --die      expectation and variance of a die: the formula and 100 000 rolls
  python3 prob.py --bayes    two machines, one scratch: which machine made the part?
  python3 prob.py --info     entropy, cross-entropy and KL for a fair coin and a model too sure of heads
  python3 prob.py --klfit    fit one Gaussian q to two bumps p, by KL(p||q) and by KL(q||p)

Seeded, so you get the same numbers as the worksheet.
"""
import sys
import numpy as np

SIGMA = 0.25          # Part 1's noise


def gaussian(x, mu, sigma):
    """The Gaussian density N(mu, sigma²) at x."""
    return np.exp(-(x - mu) ** 2 / (2 * sigma ** 2)) / np.sqrt(2 * np.pi * sigma ** 2)


def noise_samples(n=100_000):
    return np.random.default_rng(0).normal(0, SIGMA, n)


def dice_sums(dice=10, n=100_000):
    return np.random.default_rng(1).integers(1, 7, (n, dice)).sum(axis=1)


def gauss():
    e = noise_samples()
    print(f'{len(e)} draws of Part 1\'s noise, a Gaussian with mean 0 and sigma {SIGMA}')
    print(f'  sample mean {e.mean():+.4f}, sample sigma {e.std():.4f}')
    for k in (1, 2, 3):
        print(f'  within {k} sigma: {100 * np.mean(np.abs(e) <= k * SIGMA):.1f}%')
    s = dice_sums()
    print(f'sum of 10 dice, {len(s)} throws: mean {s.mean():.2f}, sigma {s.std():.2f}'
          f' (a Gaussian with mean 35 and sigma {np.sqrt(10 * 35 / 12):.2f} fits it)')


# A die: six outcomes, each with probability 1/6.
FACES = np.arange(1, 7)
P_FACE = np.full(6, 1 / 6)


def die():
    mean = np.sum(FACES * P_FACE)                       # E[x] = sum of x p(x)
    var = np.sum((FACES - mean) ** 2 * P_FACE)          # Var[x] = E[(x - E[x])²]
    rolls = np.random.default_rng(2).integers(1, 7, 100_000)
    print('a fair die      expectation   variance')
    print(f'  formula      {mean:11.4f}   {var:8.4f}')
    print(f'  100000 rolls {rolls.mean():11.4f}   {rolls.var():8.4f}')
    print(f'E[x²] = {np.sum(FACES ** 2 * P_FACE):.4f}, but (E[x])² = {mean ** 2:.4f}: '
          f'the expectation of a function is not the function of the expectation')


# Bayes: two machines make the parts. Each machine was tested on its own, so we know how often it
# scratches a part (the easy direction: cause -> observation). We find a scratch: which machine?
SHARE = {'A': 0.8, 'B': 0.2}          # prior: machine A makes 80% of the parts
P_SCRATCH = {'A': 0.1, 'B': 0.5}      # likelihood: P(scratch | machine)


def bayes():
    joint = {m: SHARE[m] * P_SCRATCH[m] for m in SHARE}          # P(machine, scratch)
    evidence = sum(joint.values())                               # P(scratch), a marginal
    print('machine  prior P(m)  likelihood P(scratch | m)  joint P(m, scratch)  posterior P(m | scratch)')
    for m in SHARE:
        print(f'   {m}       {SHARE[m]:.2f}          {P_SCRATCH[m]:.2f}                  {joint[m]:.2f}'
              f'                 {joint[m] / evidence:.3f}')
    print(f'P(scratch) = {evidence:.2f}')
    rng = np.random.default_rng(3)
    n = 1_000_000
    b = rng.random(n) < SHARE['B']
    scratched = np.where(b, rng.random(n) < P_SCRATCH['B'], rng.random(n) < P_SCRATCH['A'])
    print(f'simulated {n} parts: {scratched.sum()} scratched, {(b & scratched).sum()} of them from B'
          f' = {(b & scratched).sum() / scratched.sum():.3f}')


# Information: a fair coin p, and a model q that is too sure of heads.
P = np.array([0.5, 0.5])
Q = np.array([0.9, 0.1])


def entropy(p):
    return -np.sum(p * np.log2(p))


def cross_entropy(p, q):
    return -np.sum(p * np.log2(q))


def kl(p, q):
    return np.sum(p * np.log2(p / q))


def info():
    print(f'p (the truth): heads {P[0]}, tails {P[1]};  q (the model): heads {Q[0]}, tails {Q[1]}')
    print(f'surprise under q: heads {-np.log2(Q[0]):.3f} bits, tails {-np.log2(Q[1]):.3f} bits')
    print(f'entropy H(p) = {entropy(P):.3f} bits')
    print(f'cross-entropy H(p, q) = {cross_entropy(P, Q):.3f} bits')
    print(f'KL(p||q) = {kl(P, Q):.3f} bits   KL(q||p) = {kl(Q, P):.3f} bits')
    print(f'a classifier that gives the right class 0.9: loss -ln 0.9 = {-np.log(0.9):.3f} nats; '
          f'0.01: -ln 0.01 = {-np.log(0.01):.3f} nats')


# Forward and reverse KL: p has two bumps, q is one Gaussian. Fit q both ways on a grid.
MIX_W = np.array([0.4, 0.6])
MIX_MU = np.array([-2.0, 2.0])
MIX_S = 0.7
XG = np.linspace(-9, 9, 3601)
DX = XG[1] - XG[0]


def log_gauss(x, mu, s):
    return -(x - mu) ** 2 / (2 * s ** 2) - np.log(np.sqrt(2 * np.pi) * s)


def log_p(x):
    """log of the two-bump density, computed stably (log-sum-exp)."""
    parts = np.log(MIX_W)[:, None] + log_gauss(x[None, :], MIX_MU[:, None], MIX_S)
    m = parts.max(axis=0)
    return m + np.log(np.exp(parts - m).sum(axis=0))


def kl_grid(mus, ss, forward):
    """KL in nats for every (mu, s) pair, by summing over the x grid."""
    lp = log_p(XG)
    out = np.empty((len(mus), len(ss)))
    for a, mu in enumerate(mus):
        lq = log_gauss(XG[None, :], mu, ss[:, None])
        if forward:   # KL(p || q) = sum p (log p - log q)
            out[a] = np.sum(np.exp(lp) * (lp - lq), axis=1) * DX
        else:         # KL(q || p) = sum q (log q - log p)
            out[a] = np.sum(np.exp(lq) * (lq - lp), axis=1) * DX
    return out


def fit_q(forward):
    """Coarse grid, then a fine grid around the best point. Returns (mu, s, KL)."""
    mus, ss = np.arange(-4, 4.001, 0.05), np.arange(0.2, 4.001, 0.05)
    k = kl_grid(mus, ss, forward)
    a, b = np.unravel_index(k.argmin(), k.shape)
    mus, ss = mus[a] + np.arange(-0.05, 0.0501, 0.001), ss[b] + np.arange(-0.05, 0.0501, 0.001)
    k = kl_grid(mus, ss, forward)
    a, b = np.unravel_index(k.argmin(), k.shape)
    return mus[a], ss[b], k[a, b]


def kl_fit():
    mean = np.sum(MIX_W * MIX_MU)
    sd = np.sqrt(np.sum(MIX_W * (MIX_S ** 2 + MIX_MU ** 2)) - mean ** 2)
    print(f'p: two bumps at {MIX_MU[0]:g} and {MIX_MU[1]:g} (weights {MIX_W[0]:g}, {MIX_W[1]:g}, width {MIX_S:g});'
          f' its mean {mean:.3f}, standard deviation {sd:.3f}')
    for forward, name in ((True, 'KL(p||q)'), (False, 'KL(q||p)')):
        mu, s, k = fit_q(forward)
        print(f'q minimizing {name}: mu {mu:+.3f}, s {s:.3f}, KL {k:.4f} nats')


def main():
    parts = {'--gauss': gauss, '--die': die, '--bayes': bayes, '--info': info, '--klfit': kl_fit}
    chosen = [f for flag, f in parts.items() if flag in sys.argv] or list(parts.values())
    for k, f in enumerate(chosen):
        if k:
            print()
        f()


if __name__ == '__main__':
    main()
