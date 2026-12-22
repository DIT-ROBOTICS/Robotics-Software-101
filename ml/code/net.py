"""net.py: a three-layer neural network trained from scratch in numpy, with hand-written backprop.

  python3 net.py            everything below, in order
  python3 net.py --check    tiny 2->2->2->2 network: forward values, backprop deltas, and finite-difference check
  python3 net.py --moons    1-layer linear classifier vs 3-layer ReLU network on two moons

Seeded, so you get the same numbers as the worksheet.
"""
import sys
import numpy as np


# --- Activations and softmax -----------------------------------------------------------------
def relu(z):
    return np.maximum(0.0, z)


def relu_grad(z):
    return (z > 0.0).astype(float)


def sigmoid(z):
    return 1.0 / (1.0 + np.exp(-z))


def sigmoid_grad(z):
    s = sigmoid(z)
    return s * (1.0 - s)


def tanh_grad(z):
    return 1.0 - np.tanh(z) ** 2


def softmax(z):
    """Row-wise softmax (works on a 1D vector or a 2D batch of shape (N, K))."""
    s = z - np.max(z, axis=-1, keepdims=True)
    e = np.exp(s)
    return e / np.sum(e, axis=-1, keepdims=True)


# --- Three-layer network (ReLU hidden layers, softmax output, cross-entropy loss) ------------
def forward(x, params):
    """x: (N, D) batch of inputs. Returns (y_hat, cache) for the backward pass."""
    W1, b1, W2, b2, W3, b3 = params
    a0 = x
    z1 = a0 @ W1.T + b1
    a1 = relu(z1)
    z2 = a1 @ W2.T + b2
    a2 = relu(z2)
    z3 = a2 @ W3.T + b3
    y_hat = softmax(z3)
    return y_hat, (a0, z1, a1, z2, a2, z3, y_hat)


def cross_entropy(y_hat, y_onehot):
    """Mean negative log-likelihood over a batch."""
    return -np.mean(np.sum(y_onehot * np.log(np.clip(y_hat, 1e-12, 1.0)), axis=-1))


def backward(y_onehot, params, cache, weight_decay=0.0):
    """One backward pass across all three layers. Returns (grads, deltas)."""
    W1, b1, W2, b2, W3, b3 = params
    a0, z1, a1, z2, a2, z3, y_hat = cache
    n = len(a0)

    # Error signals delta^(l) = dL / dz^(l) (averaged over the batch of size n)
    d3 = (y_hat - y_onehot) / n                          # output layer: softmax + cross-entropy
    d2 = (d3 @ W3) * relu_grad(z2)                       # layer 2: (W3^T d3) * sigma'(z2)
    d1 = (d2 @ W2) * relu_grad(z1)                       # layer 1: (W2^T d2) * sigma'(z1)

    # Weight and bias gradients: dL / dW^(l) = delta^(l) (a^(l-1))^T
    gW3 = d3.T @ a2 + weight_decay * W3
    gb3 = d3.sum(axis=0)
    gW2 = d2.T @ a1 + weight_decay * W2
    gb2 = d2.sum(axis=0)
    gW1 = d1.T @ a0 + weight_decay * W1
    gb1 = d1.sum(axis=0)

    return (gW1, gb1, gW2, gb2, gW3, gb3), (d1, d2, d3)


# --- Tiny 2->2->2->2 example for hand checking -----------------------------------------------
def tiny_example():
    """One example through a 2->2->2->2 ReLU network with round weights."""
    x = np.array([[1.0, -0.5]])
    y = np.array([[1.0, 0.0]])                           # true class 0
    W1 = np.array([[0.5, -1.0], [-0.5, 0.5]])
    b1 = np.array([0.0, 0.0])
    W2 = np.array([[0.5, 0.5], [1.0, -0.5]])
    b2 = np.array([0.0, 0.0])
    W3 = np.array([[1.0, 0.0], [-0.5, 1.0]])
    b3 = np.array([0.0, 0.0])
    params = [W1, b1, W2, b2, W3, b3]
    y_hat, cache = forward(x, params)
    loss = cross_entropy(y_hat, y)
    grads, deltas = backward(y, params, cache)
    return x[0], y[0], params, cache, loss, grads, deltas


def finite_diff_check(x, y, params, grads, eps=1e-6):
    """Central difference (L(w+eps) - L(w-eps)) / (2 eps) for every single parameter."""
    num_grads = []
    max_err = 0.0
    for p, g in zip(params, grads):
        ng = np.zeros_like(p)
        for idx in np.ndindex(p.shape):
            orig = p[idx]
            p[idx] = orig + eps
            lp = cross_entropy(forward(x, params)[0], y)
            p[idx] = orig - eps
            lm = cross_entropy(forward(x, params)[0], y)
            p[idx] = orig
            ng[idx] = (lp - lm) / (2.0 * eps)
        num_grads.append(ng)
        max_err = max(max_err, float(np.max(np.abs(ng - g))))
    return num_grads, max_err


def check():
    x, y, params, cache, loss, grads, deltas = tiny_example()
    a0, z1, a1, z2, a2, z3, y_hat = [c[0] for c in cache]
    d1, d2, d3 = [d[0] for d in deltas]
    num_grads, max_err = finite_diff_check(x[None, :], y[None, :], params, grads)

    print('Tiny 2 -> 2 -> 2 -> 2 ReLU network (one example, true class 0)')
    print(f'  a^(0) = x = {np.round(a0, 4)}')
    print(f'  z^(1) = {np.round(z1, 4)}   a^(1) = {np.round(a1, 4)}')
    print(f'  z^(2) = {np.round(z2, 4)}   a^(2) = {np.round(a2, 4)}')
    print(f'  z^(3) = {np.round(z3, 4)}   y_hat = {np.round(y_hat, 4)}   L = {loss:.4f}')
    print('Backward pass:')
    print(f'  delta^(3) = {np.round(d3, 4)}')
    print(f'  delta^(2) = {np.round(d2, 4)}')
    print(f'  delta^(1) = {np.round(d1, 4)}')
    names = ('W^(1)', 'b^(1)', 'W^(2)', 'b^(2)', 'W^(3)', 'b^(3)')
    for name, g, ng in zip(names, grads, num_grads):
        print(f'  dL/d{name} (backprop): {np.round(g, 4).tolist()}')
        print(f'  dL/d{name} (numeric):  {np.round(ng, 4).tolist()}')
    print(f'Max |backprop - finite difference| across all 18 parameters: {max_err:.2e}')

    # One gradient-descent step on this single example, then a forward pass with the new weights
    # (used by the walkthrough walk/backprop.html).
    eta = 0.5
    new_params = [p - eta * g for p, g in zip(params, grads)]
    y_new, cache_new = forward(x[None, :], new_params)
    _, z1n, a1n, z2n, a2n, z3n, _ = [c[0] for c in cache_new]
    print(f'One gradient-descent step, eta = {eta}: every parameter p becomes p - eta * dL/dp')
    for name, p in zip(names, new_params):
        print(f'  new {name}: {np.round(p, 4).tolist()}')
    print(f'  forward again: z^(1) = {np.round(z1n, 4)}   a^(1) = {np.round(a1n, 4)}')
    print(f'                 z^(2) = {np.round(z2n, 4)}   a^(2) = {np.round(a2n, 4)}   z^(3) = {np.round(z3n, 4)}')
    print(f'  y_hat = {np.round(y_new[0], 4)}   L = {loss:.4f} -> {cross_entropy(y_new, y[None, :]):.4f}')
    losses = [loss]
    p_k = [p.copy() for p in params]
    for _ in range(5):
        yh, c = forward(x[None, :], p_k)
        g_k, _ = backward(y[None, :], p_k, c)
        p_k = [p - eta * g for p, g in zip(p_k, g_k)]
        losses.append(cross_entropy(forward(x[None, :], p_k)[0], y[None, :]))
    print('  loss after 0..5 steps: ' + '  '.join(f'{v:.4f}' for v in losses))


# --- Two moons: 1-layer linear model vs 3-layer ReLU network ---------------------------------
def moons_data(n_per_class=120, noise=0.16, seed=42):
    rng = np.random.default_rng(seed)
    t0 = rng.uniform(0.0, np.pi, n_per_class)
    t1 = rng.uniform(0.0, np.pi, n_per_class)
    c0 = np.column_stack([np.cos(t0), np.sin(t0)])
    c1 = np.column_stack([1.0 - np.cos(t1), 0.5 - np.sin(t1)])
    x = np.vstack([c0, c1]) + rng.normal(0.0, noise, (2 * n_per_class, 2))
    y = np.concatenate([np.zeros(n_per_class, dtype=int), np.ones(n_per_class, dtype=int)])
    order = rng.permutation(len(x))
    return x[order], y[order]


def one_hot(y, k=2):
    out = np.zeros((len(y), k))
    out[np.arange(len(y)), y] = 1.0
    return out


def train_linear(x, y, lr=0.5, epochs=300, batch_size=32, weight_decay=1e-3, seed=0):
    rng = np.random.default_rng(seed)
    W = np.zeros((2, 2))
    b = np.zeros(2)
    Y = one_hot(y, 2)
    n = len(x)
    for _ in range(epochs):
        perm = rng.permutation(n)
        for i in range(0, n, batch_size):
            xb, yb = x[perm[i:i + batch_size]], Y[perm[i:i + batch_size]]
            p = softmax(xb @ W.T + b)
            d = (p - yb) / len(xb)
            W -= lr * (d.T @ xb + weight_decay * W)
            b -= lr * d.sum(axis=0)
    return W, b


def train_mlp(x, y, hidden=16, lr=0.15, epochs=400, batch_size=32, weight_decay=1e-4, seed=1):
    rng = np.random.default_rng(seed)
    # He scaling for ReLU layers
    W1 = rng.normal(0.0, np.sqrt(2.0 / 2), (hidden, 2))
    b1 = np.zeros(hidden)
    W2 = rng.normal(0.0, np.sqrt(2.0 / hidden), (hidden, hidden))
    b2 = np.zeros(hidden)
    W3 = rng.normal(0.0, np.sqrt(2.0 / hidden), (2, hidden))
    b3 = np.zeros(2)
    params = [W1, b1, W2, b2, W3, b3]
    Y = one_hot(y, 2)
    n = len(x)
    losses = []
    for _ in range(epochs):
        perm = rng.permutation(n)
        for i in range(0, n, batch_size):
            xb, yb = x[perm[i:i + batch_size]], Y[perm[i:i + batch_size]]
            _, cache = forward(xb, params)
            grads, _ = backward(yb, params, cache, weight_decay=weight_decay)
            for p, g in zip(params, grads):
                p -= lr * g
        y_hat, _ = forward(x, params)
        losses.append(cross_entropy(y_hat, Y))
    return params, losses


def moons_experiment():
    xt, yt = moons_data(120, noise=0.16, seed=42)
    xs, ys = moons_data(200, noise=0.16, seed=7)
    W_lin, b_lin = train_linear(xt, yt)
    params, losses = train_mlp(xt, yt)

    p_lin_tr = softmax(xt @ W_lin.T + b_lin)
    p_lin_te = softmax(xs @ W_lin.T + b_lin)
    p_mlp_tr, _ = forward(xt, params)
    p_mlp_te, _ = forward(xs, params)

    stats = {
        'lin_train_acc': float(np.mean(p_lin_tr.argmax(axis=1) == yt)),
        'lin_test_acc': float(np.mean(p_lin_te.argmax(axis=1) == ys)),
        'lin_train_loss': float(cross_entropy(p_lin_tr, one_hot(yt))),
        'mlp_train_acc': float(np.mean(p_mlp_tr.argmax(axis=1) == yt)),
        'mlp_test_acc': float(np.mean(p_mlp_te.argmax(axis=1) == ys)),
        'mlp_train_loss': float(cross_entropy(p_mlp_tr, one_hot(yt))),
        'mlp_init_loss': float(losses[0]),
    }
    return (xt, yt), (xs, ys), (W_lin, b_lin), params, losses, stats


def moons():
    (xt, yt), (xs, ys), _, params, _, stats = moons_experiment()
    n_params = sum(p.size for p in params)
    print(f'Two moons: {len(xt)} training points, {len(xs)} test points')
    print(f'  1-layer linear (6 params):           train acc {100 * stats["lin_train_acc"]:5.1f}%'
          f'   test acc {100 * stats["lin_test_acc"]:5.1f}%   train loss {stats["lin_train_loss"]:.4f}')
    print(f'  3-layer ReLU net ({n_params} params):      train acc {100 * stats["mlp_train_acc"]:5.1f}%'
          f'   test acc {100 * stats["mlp_test_acc"]:5.1f}%   train loss {stats["mlp_train_loss"]:.4f}')


def main():
    parts = {'--check': check, '--moons': moons}
    chosen = [f for flag, f in parts.items() if flag in sys.argv] or list(parts.values())
    for k, f in enumerate(chosen):
        if k:
            print()
        f()


if __name__ == '__main__':
    main()
