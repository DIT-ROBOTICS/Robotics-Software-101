# Session plan: Course 06, Machine Learning ("Gradient Descent into Robotics")

For the presenter. Members never see this file: the worksheet shows no times. (The repo is public,
so anyone can still read it on GitHub. Keep it to timing and teaching notes.)

DRAFT: written Part by Part. Timings below are estimates for the Parts written so far; the full
table is filled in after Part 7. Target: a core of about 3.5 hours inside the 4-hour session.
Everything runs in the `dit-course` image with numpy only; no GPU, no downloads.

| Part | Time | What happens |
|---|---|---|
| 1 · Classic ML: fitting, and fitting too well | 18 min | Kept short on purpose: only what later Parts use. Open on the three-panel figure (red / green / blue): ask the room which curve they'd trust before showing the errors, and point at the shaded bands (degree 3 bends gently away, degree 11 shoots off). The "Before you read on" card. MSE as the loss; "linear in the weights" in one sentence. The gradient: partial derivatives stacked into a vector; the contour figure (point at an arrow: uphill, across the contour lines). Least squares in one sentence, then gradient descent as the way forward. Logistic regression in one sentence. Train / validation / test with the table and the U figure; answer the card. Bias and variance: the 1000-fits figure (degrees 1, 3, 10, 45 overlaid fits and dashed average error), explaining bias via the dashed error curve staying high and variance via fits scattering apart (words only, no numbers). |
| 2 · The math deep learning speaks | 22 min | A vocabulary Part: keep it brisk. Gaussian: the two-panel figure, 68 / 95 / 99.7; the ten-dice bell for the central limit theorem. Expectation as an average over samples; variance. Bayes on the two machines: say the easy direction first (each machine's scratch rate is just counted), then ask the room which machine made a scratched part before showing 56%; walk through the prior / likelihood / posterior / joint / marginal table, then pause on the "Think first" card (90% / 10% prior flips the answer to A). Information: surprise, then the table; the coin numbers show KL is not symmetric; end on "a classifier's loss is −ln q(correct)". The forward/reverse KL figure: point at the arrows; name where each shows up (ML in Part 3, the VAE in Part 6). |
| 3 · Probabilistic models: ML and MAP | 25 min | The coin first (7 heads in 10, ask for θ before the figure). Product → NLL; then the Gaussian NLL on the board: the squared error falls out, so Part 1 was ML. The loss table in one pass. MAP: Bayes with weights as the cause; Gaussian prior → λ‖w‖². Walk through the two-panel ML vs MAP figure: (a) 2-weight space (likelihood ellipses around ML, Gaussian prior circles around 0, arrow ML → MAP for n = 5, and n = 50 showing the likelihood narrowing so MAP moves back toward ML); (b) degree-11 ML vs MAP curves side by side (largest \|weight\| 59.38 → 5.73, test error 1.0328 → 0.0920, nothing removed, shaded bands showing a prior can't fix extrapolation). Mixture of Gaussians: the two-step story (pick z, then draw x); p(z \| x) is Bayes again; EM in two sentences; end on the VAE preview. |
| 4 · Neural networks and backprop | 22 min | Neuron → layer (z = Wx + b, a = σ(z)); show why stacked linear layers collapse into one. Activations table and figure (point at ReLU's slope 1 vs sigmoid's ≤ 0.25). Forward pass of the 3-layer net + softmax + cross-entropy (tie back to Part 3 NLL). Teach backprop by intuition (~6 min, no board derivation): chain rule as "how much does nudging this weight change the loss" passed backward layer by layer; walk through the forward/backward flow figure and open **Walkthrough 1 (`walk/backprop.html`)** to step through the 2→2→2→2 `net.py --check` numbers (forward, loss, backward δ and gradients, update, loss drop); point to Part 8 for the full derivation and numeric check. Mini-batch SGD, epochs, regularization bullets; vanishing gradients in 2 sentences (why ReLU + Part 5 residuals); end on the two-moons boundary (linear 88.2% vs 3-layer ReLU 98.5%). |
| 5 · CNNs, RNNs and Transformers | TBD (rough draft) | Why all-to-all layers blow up; 3-panel wiring figure; CNN (convolution, weight sharing, pooling, detection + NMS); RNN (hidden state, vanishing gradients over long steps); Transformer (tokens, embeddings, data-dependent attention, positional encoding, residuals, LMs and ViT). |
| 6 · Learning without labels | TBD (rough draft) | Autoencoders (encoder/latent/decoder); self-supervised vision (SimCLR, MAE, DINO, CLIP, why pretrained backbones beat scratch); generative models (VAE tying back to Parts 2–3, autoregressive, flow matching vs diffusion figure and why generative policies matter for robots). |
| 7 · Reinforcement learning, then deep RL | TBD (rough draft) | Markov chains → MDPs (loop figure); return, discount γ, policy, value, Bellman equation; exploration vs exploitation and tabular Q-learning; deep RL (DQN, policy gradient, PPO); imitation learning (behavior cloning) contrast; where RL shines in robotics (sim-to-real locomotion) vs bottlenecks (reward design, sample cost). |
| 8 · Go deeper | (not in the session) | Say it exists: k-means, PCA, the full three-layer backprop derivation and tiny 2→2→2→2 numeric check (8.69e-11), optimizers/normalization, plus the rough list for Parts 5–7 (GANs, diffusion math, actor–critic/PPO, model-based RL, metrics, extended page X3). |
| Take home | 5 min | Members tick the list; ask two of them to explain one item each. |

## Before the session

Check, from the top of the repo:

```bash
cd ml/code
docker run -it --rm -v "$PWD":/code dit-course python3 fit.py
```

It should print 12 rows, degree 3 at test error 0.0739 and degree 11 at 1.0328.

## Notes

- Every number on the page comes from a seeded run, so members get exactly the same output.
- `figures.py` writes `code/out/*.svg` (ignored by git, `code/.gitignore`). When run through Docker
  as root, `code/out/` belongs to root on Linux; add `--user "$(id -u):$(id -g)"` to avoid that.
- To change a figure on the page: edit `code/figures.py`, run it, then `python3 put_figures.py`
  (copies the new figures into `index.html` by their `aria-label`; if you change an aria-label,
  change it in the page too).
- The page has no code and no Try it boxes; the scripts in `code/` only make the figures and numbers. Members may rerun them, but nothing in the session depends on it.
- If Part 1 runs long: go straight from the U figure to the 1000-fits figure and say bias and variance in one sentence each.
- If Part 2 runs long: cut the E[x²] remark and the coin numbers; keep Bayes, the cross-entropy loss and the KL figure, which Parts 3 and 6 build on.
- If Part 3 runs long: show the loss table without the Laplace row, and keep EM to one sentence.
- If Part 4 runs long: keep the regularization bullets to one sentence and jump from the backprop flow figure straight to vanishing gradients and the two-moons boundary; do NOT skip the intuition of δ flowing backward through the same weights.
- Check for Part 2: `python3 prob.py --bayes` should end with `179792 scratched, 100098 of them from B = 0.557`.
- Check for Part 3: `python3 models.py --map` should show the 2-weight demo (`n = 5`: ML `(1.73, 1.57)` → MAP `(1.24, 0.77)`; `n = 50`: `(1.52, 1.43)` → `(1.49, 1.31)`) and degree-11 ML test error `1.0328` (largest |weight| `59.38`) vs MAP `0.0920` (`5.73`).
- Check for Part 4 (and Part 8 Go deeper): `python3 net.py` should show max finite-difference error `8.69e-11` across all 18 parameters, and two-moons test accuracy `88.2%` (linear) vs `98.5%` (3-layer ReLU).
