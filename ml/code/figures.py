"""figures.py: draws the worksheet's plots from the scripts' own runs, as SVG files in out/.

  python3 figures.py       then open out/*.svg in a browser
The runs are seeded, so the plots and the printed tables agree.
"""
import numpy as np
import fit
import kmeans
import pca
import models
import net
import prob
from svgplot import Axes, label, polyline, save, legend, INK, MUTED, GRID

TRAIN, NEW, MODEL = '#2266d3', '#c4561c', '#7b3fe4'     # training data, new data, the model
DEG_COLORS = ('#b84a48', '#2a7d5c', '#2f66b0')          # muted red, green, blue for degree panels
CLUSTER = ['#2266d3', '#c4561c', '#00897b']
CONTOUR = '#c3bdd8'
XS = np.linspace(-fit.X_MAX, fit.X_MAX, 400)
XTICKS = (-1.5, -1, -0.5, 0, 0.5, 1, 1.5)
XR = fit.X_MAX + 0.08


def halo(svg):
    """A white outline behind a label, so it stays readable on top of a line."""
    return svg.replace('<text ', '<text stroke="#fff" stroke-width="4" paint-order="stroke" ')


def overfit():
    """The three fits, drawn a little past the training range (shaded) so the extrapolation shows."""
    (xt, yt), _, (xs, ys) = fit.data()
    new = (xs[:40], ys[:40])
    X2 = 2.0                                  # plot to ±2; the training points lie in ±1.5
    xs2 = np.linspace(-X2, X2, 500)
    body = []
    for i, (d, col) in enumerate(zip((1, 3, 11), DEG_COLORS)):
        ax = Axes(-X2 - 0.05, X2 + 0.05, -3.2, 3.2, 42 + i * 284, 40, 248, 214)
        cid = f'ov{d}'
        w = fit.fit(xt, yt, d)
        body += ax.frame(xticks=(-2, -1, 0, 1, 2), yticks=(-2, -1, 0, 1, 2), clip_id=cid, tick_size=12.5)
        for a0, a1 in ((-X2 - 0.05, -fit.X_MAX), (fit.X_MAX, X2 + 0.05)):
            (pa, pt), (pb, _) = ax.p(a0, 3.2), ax.p(a1, 3.2)
            body.append(f'<rect x="{pa:.1f}" y="{pt:.1f}" width="{pb - pa:.1f}" height="{ax.h}" fill="#ece8f6"/>')
        body += ax.dots(*new, NEW, 2.5, hollow=True, opacity=0.75)
        body.append(ax.line(xs2, np.clip(fit.predict(w, xs2), -50, 50), col, 2.6, None, 1.0, cid))
        for a, b in (ax.p(x, y) for x, y in zip(xt, yt)):
            body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.2" fill="{TRAIN}" stroke="#fff" stroke-width="1.2"/>')
        body.append(label(ax.left, 26, f'degree {d}', f'{d} 次', 15, col, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 40, f'training error {fit.mse(w, xt, yt):.4f}',
                          f'訓練誤差 {fit.mse(w, xt, yt):.4f}', 13, TRAIN, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 59, f'error on new points {fit.mse(w, xs, ys):.4f}',
                          f'新資料上的誤差 {fit.mse(w, xs, ys):.4f}', 13, NEW, 'start', 700))
    y = 344
    body.append(f'<circle cx="48" cy="{y - 4}" r="4.2" fill="{TRAIN}" stroke="#fff" stroke-width="1"/>')
    body.append(label(60, y, f'{fit.N_TRAIN} training points', f'{fit.N_TRAIN} 個訓練點', 12.5, INK))
    body.append(f'<circle cx="198" cy="{y - 4}" r="2.6" fill="#fff" stroke="{NEW}" stroke-width="1.4"/>')
    body.append(label(210, y, 'new points (40 of 1000)', '新的點（1000 個裡的 40 個）', 12.5, INK))
    for k, col in enumerate(DEG_COLORS):
        body.append(polyline([(420 + k * 10, y - 4), (428 + k * 10, y - 4)], col, 2.8))
    body.append(label(456, y, 'fitted curve', '擬合出的曲線', 12.5, INK))
    body.append(f'<rect x="576" y="{y - 11}" width="14" height="14" fill="#ece8f6" stroke="{GRID}"/>')
    body.append(label(598, y, 'no training data here', '這裡沒有訓練資料', 12.5, INK))
    save('overfit', 880, 360,
         'Three plots of the same 12 noisy training points, which lie between x = -1.5 and 1.5, with a '
         'polynomial fitted by least squares and drawn out to x = ±2. Each panel draws its fitted curve in its '
         'own muted colour (red, green, blue) alongside 40 new points. Degree 1 is a straight line that misses '
         'the wave. Degree 3 follows the cloud of points and bends smoothly past the data. Degree 11 passes '
         'through every training point, swings between them, and shoots off the plot as soon as it leaves the '
         'data. Training error falls from 0.2401 to 0.0504 to 0; error on new points goes 0.2481, 0.0739, '
         '1.0328.', body)


def errors():
    rows = np.array(fit.errors())
    ax = Axes(-0.4, 11.4, 0.001, 6, 80, 24, 540, 270, logy=True)
    body = ax.frame(xticks=range(12), yticks=(0.001, 0.01, 0.1, 1), clip_id='err')
    d = rows[:, 0]
    tr = np.maximum(rows[:, 1], 0.001)   # degree 11's training error is 0: drawn on the floor
    body.append(ax.line(d, tr, TRAIN, 2.4, None, 1, 'err'))
    body += ax.dots(d, tr, TRAIN, 3.5)
    body.append(ax.line(d, rows[:, 2], NEW, 1.8, '6 4', 0.9, 'err'))
    body.append(ax.line(d, rows[:, 3], NEW, 2.4, None, 1, 'err'))
    body += ax.dots(d, rows[:, 3], NEW, 3.5)
    a, b = ax.p(3, rows[3, 3])
    body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="9" fill="none" stroke="{INK}" stroke-width="1.6"/>')
    body.append(halo(label(a + 14, b - 12, 'best on new data', '在新資料上最好', 12, INK, 'start', 700)))
    a, b = ax.p(11, 0.001)
    body.append(halo(label(a - 14, b - 2, '0 (off the scale)', '0（超出刻度）', 12, TRAIN, 'end', 700)))
    body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 36, 'polynomial degree (more parameters →)',
                      '多項式次數（參數越來越多 →）', 12, MUTED, 'middle'))
    body.append(label(26, ax.top + ax.h / 2, 'mean squared error (log scale)', '均方誤差（對數刻度）', 12, MUTED, 'middle')
                .replace('<text ', f'<text transform="rotate(-90 26 {ax.top + ax.h / 2:.0f})" '))
    body += legend(650, 60, [(TRAIN, 'training error', '訓練誤差', None),
                             (NEW, 'validation error', '驗證誤差', '6 4'),
                             (NEW, 'test error', '測試誤差', None)])
    body.append(label(650, 160, 'underfit ←', '欠擬合 ←', 12.5, INK, 'start', 700))
    body.append(label(650, 178, 'too simple to', '太簡單，', 12, MUTED))
    body.append(label(650, 194, 'follow the wave', '跟不上曲線', 12, MUTED))
    body.append(label(650, 224, '→ overfit', '→ 過擬合', 12.5, INK, 'start', 700))
    body.append(label(650, 242, 'fits the noise of', '連 12 個點的雜訊', 12, MUTED))
    body.append(label(650, 258, 'these 12 points', '都擬合進去', 12, MUTED))
    save('errors', 860, 340,
         'Mean squared error against polynomial degree 0 to 11, on a log scale. Training error never rises '
         'from one degree to the next, and is 0 at degree 11. Validation and test error fall until degree 3, where test error is '
         'lowest, 0.0739, then rise, to 3.86 and 1.03 at degree 11.', body)


def gradient_fig():
    """The loss of a straight line (w0, w1) as contour lines, with the gradient drawn at three points."""
    (xt, yt), _, _ = fit.data()
    X = fit.features(xt, 1)
    A = X.T @ X / len(xt)                    # L(w) = L* + (w - w*)ᵀ A (w - w*): its contours are ellipses
    wst = fit.fit(xt, yt, 1)
    lst = fit.mse(wst, xt, yt)
    ax = Axes(-1.7, 1.5, -0.6, 2.6, 70, 20, 330, 330)
    body = ax.frame(xticks=(-1, 0, 1), yticks=(0, 1, 2), clip_id='gr')
    vals, vecs = np.linalg.eigh(A)
    t = np.linspace(0, 2 * np.pi, 120)
    for level in (0.1, 0.4, 0.9, 1.6, 2.5):
        pts = wst[:, None] + vecs @ (np.stack([np.cos(t), np.sin(t)]) * np.sqrt(level / vals)[:, None])
        body.append(ax.line(pts[0], pts[1], CONTOUR, 1.3, None, 1, 'gr'))
    a, b = ax.p(*wst)
    body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="{INK}"/>')
    body.append(halo(label(a + 9, b + 18, 'bottom: ∇L = (0, 0)', '碗底：∇L = (0, 0)', 12, INK, 'start', 700)))
    k = 0.25                                 # arrow length = 0.25 × the gradient
    # (point, where its own label goes, where the gradient's label goes)
    for w, pl, gl in ((np.array([0.0, 0.0]), (10, 4, 'start'), (10, 4, 'start')),
                      (np.array([-1.0, 1.6]), (6, 18, 'start'), (-4, -10, 'start')),
                      (np.array([0.8, 1.6]), (-8, 18, 'end'), (-6, -10, 'end'))):
        g = fit.gradient(w, xt, yt)
        (a0, b0), (a1, b1) = ax.p(*w), ax.p(*(w + k * g))
        ang = np.arctan2(b1 - b0, a1 - a0)
        tip = [(a1, b1), (a1 - 11 * np.cos(ang - 0.4), b1 - 11 * np.sin(ang - 0.4)),
               (a1 - 11 * np.cos(ang + 0.4), b1 - 11 * np.sin(ang + 0.4))]
        body.append(f'<path d="M{a0:.1f} {b0:.1f} L{a1:.1f} {b1:.1f}" stroke="{NEW}" stroke-width="2.6"/>')
        body.append('<polygon points="' + ' '.join(f'{p:.1f},{q:.1f}' for p, q in tip) + f'" fill="{NEW}"/>')
        body.append(f'<circle cx="{a0:.1f}" cy="{b0:.1f}" r="4.5" fill="{TRAIN}"/>')
        body.append(halo(label(a0 + pl[0], b0 + pl[1], f'w = ({w[0]:g}, {w[1]:g})', None, 12, TRAIN, pl[2], 700)))
        body.append(halo(label(a1 + gl[0], b1 + gl[1], f'∇L = ({g[0]:.2f}, {g[1]:.2f})', None, 12, NEW, gl[2], 700)))
    body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 36, 'w₀ (height of the line at x = 0)', 'w₀（直線在 x = 0 的高度）', 12, MUTED, 'middle'))
    body.append(label(26, ax.top + ax.h / 2, 'w₁ (slope)', 'w₁（斜率）', 12, MUTED, 'middle')
                .replace('<text ', f'<text transform="rotate(-90 26 {ax.top + ax.h / 2:.0f})" '))
    tx = 440
    body.append(label(tx, 50, 'The loss of a straight line ŷ = w₀ + w₁x:', '直線 ŷ = w₀ + w₁x 的 loss：', 13, INK, 'start', 700))
    body.append(label(tx, 68, 'each point of the plot is one pair of weights', '圖上每一點是一組權重', 13, INK, 'start', 700))
    body.append(polyline([(tx, 100), (tx + 26, 100)], CONTOUR, 1.3))
    body.append(label(tx + 34, 104, 'contour lines: equal loss, like a map', '等高線：loss 一樣的地方，', 12.5, INK))
    body.append(label(tx + 34, 121, f'of a valley (L = {lst:.2f} at the bottom)', f'就像山谷的地圖（谷底 L = {lst:.2f}）', 12.5, INK))
    body.append(polyline([(tx, 150), (tx + 26, 150)], NEW, 2.6))
    body.append(label(tx + 34, 154, 'the gradient ∇L at a point (drawn ¼ long):', '某一點的梯度 ∇L（畫成 ¼ 長）：', 12.5, INK))
    body.append(label(tx + 34, 171, 'it points uphill, across the contour lines,', '它指向上坡、垂直穿過等高線，', 12.5, INK))
    body.append(label(tx + 34, 188, 'and is longer where the slope is steeper', '坡越陡就越長', 12.5, INK))
    body.append(label(tx, 224, 'Downhill is the opposite way, −∇L:', '下坡就是反方向 −∇L：', 12.5, MUTED))
    body.append(label(tx, 241, 'that is where gradient descent steps (Part 4).', '梯度下降就往那裡走（第 4 部分）。', 12.5, MUTED))
    save('gradient', 880, 400,
         'Contour lines of the loss of a straight line, over its two weights: w0 across, w1 up. They are '
         f'nearly circles around the bottom, at w0 {wst[0]:.2f}, w1 {wst[1]:.2f}, where the gradient is zero. '
         'At three points around it the gradient is drawn as an arrow; each points uphill, away from the '
         'bottom and across the contour lines.', body)


def bias_var():
    body = []
    tags = {1: ('high bias, low variance', '偏差大、變異小'),
            3: ('low bias, low variance', '偏差小、變異小'),
            10: ('low bias, high variance', '偏差小、變異大')}
    for i, (d, col) in enumerate(zip((1, 3, 10), DEG_COLORS)):
        xs, preds, _, _, _ = fit.bias_variance(d)
        avg_err = np.mean(np.abs(preds - fit.truth(xs)), axis=0)
        ax = Axes(-XR, XR, -2.2, 2.2, 42 + i * 284, 40, 248, 200)
        cid = f'bv{d}'
        body += ax.frame(xticks=(-1.5, 0, 1.5), yticks=(-2, -1, 0, 1, 2), clip_id=cid, tick_size=12.5)
        for p in preds[:45]:
            body.append(ax.line(xs, np.clip(p, -20, 20), col, 1.0, None, 0.28, cid))
        body.append(ax.line(xs, avg_err, INK, 1.7, '5 4', 0.9, cid))
        body.append(label(ax.left, 26, f'degree {d}', f'{d} 次', 15, col, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 40, *tags[d], 13, col, 'start', 700))
    y = 316
    for k, col in enumerate(DEG_COLORS):
        body.append(polyline([(42 + k * 10, y - 4), (50 + k * 10, y - 4)], col, 2.0, None, 0.65))
    body.append(label(78, y, f'45 of 1000 fits (each on {fit.N_TRAIN} points)',
                      f'1000 次擬合裡的 45 次（每次 {fit.N_TRAIN} 個點）', 12.5, INK))
    body.append(polyline([(386, y - 4), (414, y - 4)], INK, 1.7, '5 4', 0.9))
    body.append(label(422, y, 'average error at x', '各處的平均誤差', 12.5, INK))
    save('biasvar', 880, 332,
         'The same degree fitted to 1000 different training sets of 12 noisy points, 45 overlaid fits drawn per '
         'panel in red, green, and blue with a dashed black curve showing the average error at each x. Degree 1: '
         'the lines agree with each other, but the dashed error curve stays high across the wave (high bias, low '
         'variance). Degree 3: the fits stay tight and the average error is low everywhere (low bias, low '
         'variance). Degree 10: single fits swing wildly apart, especially near the edges, driving the error up '
         '(low bias, high variance).', body)


def kmeans_fig():
    x = kmeans.data()
    hist = kmeans.kmeans(x)
    show = [(0, f'start: {kmeans.K} random points as centres', f'開始：隨機選 {kmeans.K} 個點當中心'),
            (1, 'after 1 round', '1 輪之後'),
            (len(hist) - 1, f'after {len(hist) - 1} rounds: nothing moves', f'{len(hist) - 1} 輪之後：不再變動')]
    body = []
    for i, (step, en, zh) in enumerate(show):
        centres, assign, cost = hist[step]
        ax = Axes(-2.2, 2.2, -2.2, 2.2, 20 + i * 290, 40, 260, 260)
        body += ax.frame()
        for j in range(kmeans.K):
            body += ax.dots(x[assign == j, 0], x[assign == j, 1], CLUSTER[j], 2.8, opacity=0.75)
        for j, (cx, cy) in enumerate(centres):
            a, b = ax.p(cx, cy)
            body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="9" fill="#fff" stroke="{INK}" stroke-width="2"/>')
            body.append(f'<path d="M{a - 5:.1f} {b:.1f} H{a + 5:.1f} M{a:.1f} {b - 5:.1f} V{b + 5:.1f}" stroke="{CLUSTER[j]}" stroke-width="2.6"/>')
        body.append(label(ax.left, 28, en, zh, 13, INK, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 22, f'cost {cost:.4f}', f'cost {cost:.4f}', 12.5, MUTED))
    body.append(label(20, 350, 'Each dot is coloured by the centre (⊕) it is nearest to. '
                      'Cost: the mean squared distance from each point to its centre.',
                      '每個點的顏色代表離它最近的中心（⊕）。cost：每個點到自己中心距離平方的平均。', 12, MUTED))
    save('kmeans', 880, 362,
         'k-means with k equal to 3 on 150 unlabelled points that form three loose groups. At the start, the '
         'three centres are three random points, two of them in the bottom group. After one round the centres '
         'have moved, but two still share the bottom group. After 6 rounds each centre sits in the middle of one '
         'group, 50 points each, and the cost has fallen to 0.247.', body)


def pca_fig():
    x = pca.data()
    mean, var, vec = pca.pca(x)
    ax = Axes(140, 200, 140, 200, 70, 20, 300, 300)
    ticks = (150, 160, 170, 180, 190)
    body = ax.frame(xticks=ticks, yticks=ticks)
    body += ax.dots(x[:, 0], x[:, 1], TRAIN, 2.6, opacity=0.6)
    for i, color in ((0, MODEL), (1, NEW)):
        s = 2 * np.sqrt(var[i])
        (a0, b0), (a1, b1) = ax.p(*(mean - s * vec[:, i])), ax.p(*(mean + s * vec[:, i]))
        body.append(f'<path d="M{a0:.1f} {b0:.1f} L{a1:.1f} {b1:.1f}" stroke="{color}" stroke-width="3.2" stroke-linecap="round"/>')
    a, b = ax.p(*mean)
    body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4" fill="{INK}"/>')
    body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 36, 'height (cm)', '身高（cm）', 12, MUTED, 'middle'))
    body.append(label(22, ax.top + ax.h / 2, 'arm span (cm)', '臂展（cm）', 12, MUTED, 'middle')
                .replace('<text ', f'<text transform="rotate(-90 22 {ax.top + ax.h / 2:.0f})" '))
    tx = 420
    p1, p2 = 100 * var[0] / var.sum(), 100 * var[1] / var.sum()
    body.append(polyline([(tx, 64), (tx + 30, 64)], MODEL, 3.2))
    body.append(label(tx + 40, 60, f'component 1: {p1:.1f}% of the spread', f'第 1 主成分：佔散布的 {p1:.1f}%', 13, INK, 'start', 700))
    body.append(label(tx + 40, 80, f'direction ({vec[0, 0]:.2f}, {vec[1, 0]:.2f}): both grow together', f'方向 ({vec[0, 0]:.2f}, {vec[1, 0]:.2f})：兩個一起變大', 12.5, MUTED))
    body.append(label(tx + 40, 97, '= how big the person is', '＝這個人有多大', 12.5, MUTED))
    body.append(polyline([(tx, 134), (tx + 30, 134)], NEW, 3.2))
    body.append(label(tx + 40, 130, f'component 2: {p2:.1f}% of the spread', f'第 2 主成分：佔散布的 {p2:.1f}%', 13, INK, 'start', 700))
    body.append(label(tx + 40, 150, f'direction ({vec[0, 1]:.2f}, {vec[1, 1]:.2f}): one up, one down', f'方向 ({vec[0, 1]:.2f}, {vec[1, 1]:.2f})：一個加、一個減', 12.5, MUTED))
    body.append(label(tx + 40, 167, '= arms longer or shorter than the height', '＝手臂比身高長還是短', 12.5, MUTED))
    body.append(label(tx, 214, 'Each line is 4 standard deviations long', '每條線長 4 個標準差，', 12, MUTED))
    body.append(label(tx, 231, '(± 2 around the mean, the black dot).', '中心是平均值（黑點）。', 12, MUTED))
    body.append(label(tx, 248, 'PCA found both directions from the', 'PCA 只從資料就找到這兩個方向，', 12, MUTED))
    body.append(label(tx, 265, 'data alone: nobody told it about "size".', '沒有人告訴它什麼是「大小」。', 12, MUTED))
    save('pca', 860, 376,
         'A scatter of the height against the arm span of 200 people. The points lie along the diagonal. '
         f'PCA finds component 1 along the diagonal, both growing together, overall size, with {p1:.1f} percent '
         f'of the spread, and component 2 across it, arms longer or shorter than the height, with {p2:.1f} percent.', body)


def gauss_fig():
    """Left: Part 1's noise, 100 000 draws, and its Gaussian. Right: the sum of 10 dice is a bell too."""
    body = []
    e = prob.noise_samples()
    ax = Axes(-1, 1, 0, 1.8, 50, 40, 360, 220)
    body += ax.frame(xticks=(-0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75), yticks=(0, 0.5, 1, 1.5))
    edges = np.linspace(-1, 1, 41)
    counts, _ = np.histogram(e, edges)
    dens = counts / (len(e) * (edges[1] - edges[0]))
    for lo, hi, d in zip(edges[:-1], edges[1:], dens):
        inside = abs((lo + hi) / 2) < prob.SIGMA
        (a0, b0), (a1, b1) = ax.p(lo, d), ax.p(hi, 0)
        body.append(f'<rect x="{a0 + 0.6:.1f}" y="{b0:.1f}" width="{a1 - a0 - 1.2:.1f}" height="{b1 - b0:.1f}" '
                    f'fill="{TRAIN if inside else "#b9cdee"}"/>')
    xs = np.linspace(-1, 1, 300)
    body.append(ax.line(xs, prob.gaussian(xs, 0, prob.SIGMA), INK, 2.2))
    within = 100 * np.mean(np.abs(e) <= prob.SIGMA)
    a, b = ax.p(0, 0.75)
    body.append(halo(label(a, b, f'{within:.1f}% within ±σ', f'{within:.1f}% 落在 ±σ 內', 12.5, '#fff', 'middle', 700))
                .replace('stroke="#fff"', f'stroke="{TRAIN}"'))
    body.append(label(ax.left, 26, "Part 1's noise: 100 000 draws", '第 1 部分的雜訊：抽 100 000 次', 13, INK, 'start', 700))
    body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 34, 'noise value (σ = 0.25)', '雜訊的值（σ = 0.25）', 12, MUTED, 'middle'))
    s = prob.dice_sums()
    ax = Axes(9.5, 60.5, 0, 0.085, 490, 40, 360, 220)
    body += ax.frame(xticks=(10, 20, 30, 40, 50, 60), yticks=(0, 0.04, 0.08))
    vals, counts = np.unique(s, return_counts=True)
    for v, c in zip(vals, counts):
        (a0, b0), (a1, b1) = ax.p(v - 0.42, c / len(s)), ax.p(v + 0.42, 0)
        body.append(f'<rect x="{a0:.1f}" y="{b0:.1f}" width="{a1 - a0:.1f}" height="{b1 - b0:.1f}" fill="{NEW}" opacity=".75"/>')
    xs = np.linspace(10, 60, 300)
    body.append(ax.line(xs, prob.gaussian(xs, 35, np.sqrt(10 * 35 / 12)), INK, 2.2))
    body.append(label(ax.left, 26, 'The sum of 10 dice: 100 000 throws', '10 顆骰子的總和：丟 100 000 次', 13, INK, 'start', 700))
    body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 34, 'sum of the 10 dice', '10 顆骰子的總和', 12, MUTED, 'middle'))
    body.append(polyline([(50, 330), (76, 330)], INK, 2.2))
    body.append(label(84, 334, 'the Gaussian with the same mean and σ', '平均和 σ 都一樣的高斯分布', 12.5, INK))
    body.append(label(400, 334, 'bars: how often each value came up (as a density)', '長條：每個值出現的頻率（以密度表示）', 12.5, MUTED))
    save('gauss', 880, 346,
         'Two histograms with a Gaussian curve on each. Left: 100 000 draws of Part 1\'s noise, mean 0 and standard '
         f'deviation 0.25; the bars within one standard deviation hold {within:.1f} percent of the draws. Right: the sum of '
         '10 dice thrown 100 000 times, from 10 to 60, piles up in a bell around 35 that a Gaussian with standard '
         'deviation 5.40 fits closely.', body)


def bayes_fig():
    """Counts out of 100 parts: who made them, then only the scratched ones."""
    n = 100
    a, b = round(n * prob.SHARE['A']), round(n * prob.SHARE['B'])
    sa, sb = round(a * prob.P_SCRATCH['A']), round(b * prob.P_SCRATCH['B'])
    body = []
    left, w = 40, 800
    rows = [(f'all {n} parts', f'全部 {n} 個零件', a, b, f'{a} from machine A', f'{a} 個來自機器 A',
             f'{b} from B', f'{b} 個來自 B'),
            (f'the {sa + sb} with a scratch', f'有刮痕的 {sa + sb} 個', sa, sb,
             f'{sa} from A (1 in 10 of its {a})', f'{sa} 個來自 A（它那 {a} 個的十分之一）',
             f'{sb} from B (1 in 2 of its {b})', f'{sb} 個來自 B（它那 {b} 個的一半）')]
    for k, (en, zh, x1, x2, l1, l1z, l2, l2z) in enumerate(rows):
        top = 50 + k * 100
        body.append(label(left, top - 12, en, zh, 13.5, INK, 'start', 700))
        wa, wb = w * x1 / (x1 + x2), w * x2 / (x1 + x2)
        body.append(f'<rect x="{left}" y="{top}" width="{wa:.1f}" height="38" fill="#c9d6ec"/>')
        body.append(f'<rect x="{left + wa:.1f}" y="{top}" width="{wb:.1f}" height="38" fill="{NEW}"/>')
        body.append(label(left + 10, top + 24, l1, l1z, 12.5, INK, 'start', 700))
        body.append(label(left + w - 10, top + 24, l2, l2z, 12.5, '#fff', 'end', 700))
    body.append(label(left, 242, f'A scratched part came from machine B with probability {sb}/{sa + sb} = {sb / (sa + sb):.0%}, '
                      'though B makes only a fifth of the parts.',
                      f'有刮痕的零件來自機器 B 的機率是 {sb}/{sa + sb} = {sb / (sa + sb):.0%}，雖然 B 只做了五分之一的零件。',
                      13, INK, 'start', 700))
    save('bayes', 880, 260,
         f'Two bars. The first is all {n} parts: {a} from machine A and {b} from machine B. The second is the '
         f'{sa + sb} parts with a scratch: {sa} from A and {sb} from B, so a scratched part came from B with '
         f'probability {sb}/{sa + sb}, about {sb / (sa + sb):.0%}.', body)


def kl_fig():
    """Fit one Gaussian q to two bumps p: by KL(p||q) (left) and by KL(q||p) (right)."""
    xs = prob.XG[(prob.XG >= -6) & (prob.XG <= 6)]
    p = np.exp(prob.log_p(xs))
    body = []
    panels = [(True, 'q minimizes KL(p ‖ q): it covers both bumps', 'q 讓 KL(p ‖ q) 最小：蓋住兩個山峰'),
              (False, 'q minimizes KL(q ‖ p): it picks one bump', 'q 讓 KL(q ‖ p) 最小：只挑一個山峰')]
    for i, (forward, en, zh) in enumerate(panels):
        mu, s, _ = prob.fit_q(forward)
        q = np.exp(prob.log_gauss(xs, mu, s))
        ax = Axes(-6, 6, 0, 0.62, 40 + i * 430, 46, 380, 210)
        cid = f'kl{i}'
        body += ax.frame(xticks=(-6, -4, -2, 0, 2, 4, 6), yticks=(), clip_id=cid)
        pts = [ax.p(x, y) for x, y in zip(xs, p)]
        a0, b0 = ax.p(xs[0], 0)
        a1, _ = ax.p(xs[-1], 0)
        d = f'M{a0:.1f} {b0:.1f} ' + ' '.join(f'L{a:.1f} {b:.1f}' for a, b in pts) + f' L{a1:.1f} {b0:.1f} Z'
        body.append(f'<path d="{d}" fill="{TRAIN}" fill-opacity="0.18" stroke="{TRAIN}" stroke-width="2"/>')
        body.append(ax.line(xs, q, MODEL, 2.8, None, 1, cid))
        body.append(label(ax.left, 28, en, zh, 13.5, INK, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 38, f'q: mean {mu:.2f}, standard deviation {s:.2f}',
                          f'q：平均 {mu:.2f}，標準差 {s:.2f}', 12, MODEL, 'start', 700))
        if forward:     # up-arrows at the two peaks: where p > 0, q may not be 0
            for xm in prob.MIX_MU:
                x0, y0 = ax.p(xm, 0.02)
                _, y1 = ax.p(xm, 0.14)
                body.append(f'<path d="M{x0:.1f} {y0:.1f} V{y1 + 6:.1f}" stroke="{NEW}" stroke-width="2.4"/>')
                body.append(f'<polygon points="{x0 - 6:.1f},{y1 + 8:.1f} {x0 + 6:.1f},{y1 + 8:.1f} {x0:.1f},{y1 - 4:.1f}" fill="{NEW}"/>')
            body.append(halo(label(ax.left + 8, ax.top + 18, 'p > 0 here, so q must not be 0', 'p > 0 的地方，q 不能是 0',
                                   12, NEW, 'start', 700)))
        else:           # down-arrows where p is about 0: q must be about 0 there too
            for xm in (0.0, 4.4):
                x0, y0 = ax.p(xm, 0.16)
                _, y1 = ax.p(xm, 0.02)
                body.append(f'<path d="M{x0:.1f} {y0:.1f} V{y1 - 6:.1f}" stroke="{NEW}" stroke-width="2.4"/>')
                body.append(f'<polygon points="{x0 - 6:.1f},{y1 - 8:.1f} {x0 + 6:.1f},{y1 - 8:.1f} {x0:.1f},{y1 + 4:.1f}" fill="{NEW}"/>')
            body.append(halo(label(ax.left + 8, ax.top + 18, 'p ≈ 0 here, so q must be ≈ 0', 'p ≈ 0 的地方，q 也得 ≈ 0',
                                   12, NEW, 'start', 700)))
    y = 318
    body.append(f'<rect x="40" y="{y - 11}" width="22" height="12" fill="{TRAIN}" fill-opacity="0.18" stroke="{TRAIN}" stroke-width="2"/>')
    body.append(label(70, y, 'p: the truth, two bumps', 'p：真實的分布，兩個山峰', 12.5, INK))
    body.append(polyline([(290, y - 5), (316, y - 5)], MODEL, 2.8))
    body.append(label(324, y, 'q: one Gaussian, fitted numerically', 'q：一個高斯分布，用數值擬合', 12.5, INK))
    save('klfit', 880, 332,
         'Two plots of the same density p with two bumps, at -2 and 2, and one Gaussian q fitted to it. Left: '
         'the q that minimizes KL(p||q) is wide, centred between the bumps, and covers both; arrows at the two '
         'peaks mark where p is large, so q cannot be zero there. Right: the q that minimizes KL(q||p) sits on the '
         'right bump only and is narrow; arrows between the bumps and in the tail mark where p is about zero, so q must be too.', body)


def info_fig():
    """Three distributions over four outcomes, as grouped bars, with the numbers beside them."""
    dists = [(prob.P, TRAIN, 'p, the truth', 'p，真實的分布'), (prob.Q, NEW, 'q, uniform', 'q，平均分布'),
             (prob.Q2, MODEL, "q′, too sure of A", "q′，太相信 A")]
    ax = Axes(-0.5, 3.5, 0, 0.8, 60, 30, 380, 220)
    body = ax.frame(yticks=(0, 0.2, 0.4, 0.6, 0.8))
    for k, (d, c, _, _) in enumerate(dists):
        for j, v in enumerate(d):
            (a0, b0), (a1, b1) = ax.p(j - 0.36 + k * 0.24, v), ax.p(j - 0.36 + (k + 1) * 0.24 - 0.03, 0)
            body.append(f'<rect x="{a0:.1f}" y="{b0:.1f}" width="{a1 - a0:.1f}" height="{b1 - b0:.1f}" fill="{c}"/>')
    for j, name in enumerate('ABCD'):
        a, _ = ax.p(j, 0)
        body.append(label(a, ax.top + ax.h + 18, name, None, 13, INK, 'middle', 700))
    body.append(label(ax.left - 40, ax.top - 12, 'probability', '機率', 12, MUTED))
    tx = 490
    for k, (d, c, en, zh) in enumerate(dists):
        y = 50 + k * 24
        body.append(f'<rect x="{tx}" y="{y - 11}" width="14" height="14" fill="{c}"/>')
        body.append(label(tx + 22, y, en, zh, 12.5, INK))
    rows = [('entropy H(p)', '熵 H(p)', f'{prob.entropy(prob.P):.2f} bits'),
            ('cross-entropy H(p, q)', '交叉熵 H(p, q)', f'{prob.cross_entropy(prob.P, prob.Q):.2f} bits'),
            ("cross-entropy H(p, q′)", "交叉熵 H(p, q′)", f'{prob.cross_entropy(prob.P, prob.Q2):.2f} bits'),
            ('KL(p ‖ q) = 2.00 − 1.75', 'KL(p ‖ q) = 2.00 − 1.75', f'{prob.kl(prob.P, prob.Q):.2f} bits'),
            ("KL(p ‖ q′) = 1.92 − 1.75", "KL(p ‖ q′) = 1.92 − 1.75", f'{prob.kl(prob.P, prob.Q2):.2f} bits')]
    for k, (en, zh, v) in enumerate(rows):
        y = 150 + k * 22
        body.append(label(tx, y, en, zh, 12.5, INK))
        body.append(label(tx + 330, y, v, None, 12.5, INK, 'end', 700))
    save('info', 880, 290,
         'Grouped bars over four outcomes A to D. The truth p is 0.5, 0.25, 0.125, 0.125. The uniform model q gives '
         'each 0.25. The model q prime gives A 0.7 and the others 0.1 each. Beside the bars: the entropy of p is 1.75 '
         'bits, the cross-entropy is 2.00 bits with q and 1.92 bits with q prime, so the KL divergence is 0.25 and '
         '0.17 bits.', body)


def coin_fig():
    """The likelihood of each coin after 7 heads in 10, and its negative log."""
    th = np.linspace(0.005, 0.995, 400)
    L = models.coin_likelihood(th)
    body = []
    panels = [(L, 0, 0.0025, (0, 0.001, 0.002), '{:g}', 'likelihood p(data | θ)', '似然 p(data | θ)', 'highest'),
              (-np.log(L), 5, 25, (5, 10, 15, 20, 25), '{:g}', 'negative log-likelihood −ln p(data | θ)',
               '負對數似然 −ln p(data | θ)', 'lowest')]
    for i, (y, y0, y1, yt, fmt, en, zh, word) in enumerate(panels):
        ax = Axes(0, 1, y0, y1, 70 + i * 430, 46, 340, 200)
        cid = f'coin{i}'
        body += ax.frame(xticks=(0, 0.2, 0.4, 0.6, 0.8, 1), yticks=yt, clip_id=cid, fmt=fmt)
        body.append(ax.line(th, y, MODEL, 2.8, None, 1, cid))
        a, b = ax.p(0.7, models.coin_likelihood(0.7) if i == 0 else -np.log(models.coin_likelihood(0.7)))
        _, bb = ax.p(0.7, y0)
        body.append(f'<path d="M{a:.1f} {b:.1f} V{bb:.1f}" stroke="{NEW}" stroke-width="1.6" stroke-dasharray="4 3"/>')
        body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="5" fill="{NEW}"/>')
        body.append(halo(label(a + 10 if i == 0 else a + 4, b + (16 if i == 0 else -40), f'{word} at θ = 0.7', '最高點在 θ = 0.7' if i == 0 else '最低點在 θ = 0.7',
                               12.5, NEW, 'start' if i == 0 else 'middle', 700)))
        body.append(label(ax.left, 28, en, zh, 13.5, INK, 'start', 700))
        body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 36, 'θ, the coin’s chance of heads', 'θ：這枚硬幣出現正面的機率',
                          12, MUTED, 'middle'))
    save('coin', 880, 300,
         'Two curves over theta, the chance of heads, after 7 heads in 10 throws. Left: the likelihood '
         'theta to the 7th times (1 minus theta) cubed, a hump with its highest point at theta = 0.7. Right: its '
         'negative logarithm, a valley with its lowest point at the same theta = 0.7.', body)


def map_fig():
    """Two-panel intuition for ML vs MAP:
    (a) Weight space for a 2-weight line: likelihood ellipses, prior circles around 0, arrow ML -> MAP,
        shown for n = 5 (prior pulls strongly) and n = 50 (likelihood narrows, MAP moves toward ML).
    (b) Part 1's degree-11 fit by ML vs MAP side by side, with test error and largest weight on each.
    """
    body = []

    # --- Panel (a): Weight space (equal aspect ratio so Gaussian prior contours are true circles) ---
    body.append(label(22, 24, '(a) In weight space (2 weights: w₀, w₁): the prior pulls weights toward 0',
                      '(a) 在權重空間（2 個權重 w₀、w₁）：先驗把權重往 0 拉', 13.5, INK, 'start', 700))

    t = np.linspace(0, 2 * np.pi, 140)
    w_panels = [
        (5, 56, 'Few points (n = 5)', '資料少（n = 5）'),
        (50, 326, 'More data (n = 50): likelihood narrows', '資料變多（n = 50）：似然變窄'),
    ]
    for idx, (n, left, sub_en, sub_zh) in enumerate(w_panels):
        A_lik, w_ml, w_map = models.map_2d(n)
        ax = Axes(-0.6, 2.5, -0.6, 2.5, left, 56, 208, 208)
        cid = f'mapw{idx}'
        body += ax.frame(xticks=(0, 1, 2), yticks=(0, 1, 2), clip_id=cid)
        body.append(label(left, 46, sub_en, sub_zh, 12.5, INK, 'start', 700))

        # Subtle zero reference axes through (0, 0)
        ox, oy = ax.p(0, 0)
        body.append(f'<path d="M{ox:.1f} {ax.top} V{ax.top + ax.h}" stroke="#b8c1ce" stroke-width="1"/>')
        body.append(f'<path d="M{ax.left} {oy:.1f} H{ax.left + ax.w}" stroke="#b8c1ce" stroke-width="1"/>')

        # Gaussian prior contours: circles around (0, 0) at 1, 2, 3, 4 * tau
        for k in (1, 2, 3, 4):
            r = k * models.MAP2D_TAU
            body.append(ax.line(r * np.cos(t), r * np.sin(t), NEW, 1.35, '4 3', 0.72, cid))

        # Likelihood contours: ellipses around w_ml at fixed 2 * delta_NLL = 1, 3, 6
        vals, vecs = np.linalg.eigh(A_lik)
        for q in (1.0, 3.0, 6.0):
            pts = w_ml[:, None] + vecs @ (np.stack([np.cos(t), np.sin(t)]) * np.sqrt(q / vals)[:, None])
            body.append(ax.line(pts[0], pts[1], TRAIN, 1.45, None, 0.8, cid))

        # Origin dot
        body.append(f'<circle cx="{ox:.1f}" cy="{oy:.1f}" r="3.2" fill="{NEW}"/>')
        body.append(halo(label(ox - 5, oy + 15, '0', None, 11, NEW, 'end', 700)))

        # ML and MAP points + arrow ML -> MAP
        mlx, mly = ax.p(*w_ml)
        mpx, mpy = ax.p(*w_map)
        dist_px = np.hypot(mpx - mlx, mpy - mly)
        if dist_px > 12:
            ux, uy = (mpx - mlx) / dist_px, (mpy - mly) / dist_px
            body.append(_arrow(mlx + 5.5 * ux, mly + 5.5 * uy, mpx - 6.0 * ux, mpy - 6.0 * uy, MODEL, 2.4, 7.5))
        body.append(f'<circle cx="{mlx:.1f}" cy="{mly:.1f}" r="4.8" fill="{TRAIN}" stroke="#fff" stroke-width="1.2"/>')
        body.append(f'<circle cx="{mpx:.1f}" cy="{mpy:.1f}" r="5.0" fill="{MODEL}" stroke="#fff" stroke-width="1.2"/>')

        if idx == 0:
            body.append(halo(label(mlx + 7, mly - 6, 'ML', None, 12, TRAIN, 'start', 700)))
            body.append(halo(label(mpx + 8, mpy + 5, 'MAP', None, 12, MODEL, 'start', 700)))
            body.append(halo(label(184, 134, 'pulled toward 0', '先驗把它', 11.5, MODEL, 'end', 700)))
            body.append(halo(label(184, 149, 'by the prior', '往 0 拉', 11.5, MODEL, 'end', 700)))
        else:
            body.append(halo(label(mlx + 7, mly - 6, 'ML', None, 12, TRAIN, 'start', 700)))
            body.append(halo(label(mpx - 8, mpy + 14, 'MAP', None, 12, MODEL, 'end', 700)))
            body.append(halo(label(left + 8, 72, 'data wins:', '資料夠多：', 11.5, TRAIN, 'start', 700)))
            body.append(halo(label(left + 8, 87, 'MAP → ML', 'MAP 靠近 ML', 11.5, TRAIN, 'start', 700)))

        body.append(label(left + ax.w / 2, ax.top + ax.h + 31, 'w₀', None, 12, MUTED, 'middle'))
    body.append(label(20, 160, 'w₁', None, 12, MUTED, 'middle')
                .replace('<text ', '<text transform="rotate(-90 20 160)" '))

    # Legend and takeaway on the right of Panel (a)
    lx = 564
    body.append(f'<ellipse cx="{lx + 12}" cy="76" rx="11" ry="6" transform="rotate(-28 {lx + 12} 76)" fill="none" stroke="{TRAIN}" stroke-width="1.6"/>')
    body.append(label(lx + 30, 80, 'likelihood p(data | w)', '似然 p(data | w)', 12.5, INK))
    body.append(f'<circle cx="{lx + 12}" cy="105" r="7.5" fill="none" stroke="{NEW}" stroke-width="1.5" stroke-dasharray="3 2.5"/>')
    body.append(label(lx + 30, 109, 'Gaussian prior p(w) around 0', '以 0 為中心的高斯先驗 p(w)', 12.5, INK))
    body.append(f'<circle cx="{lx + 12}" cy="135" r="4.8" fill="{TRAIN}"/>')
    body.append(label(lx + 30, 139, 'ML (centre of likelihood)', 'ML（似然的中心）', 12.5, INK))
    body.append(f'<circle cx="{lx + 12}" cy="164" r="5.0" fill="{MODEL}"/>')
    body.append(label(lx + 30, 168, 'MAP (compromise: data + prior)', 'MAP（折衷：資料＋先驗）', 12.5, INK))
    body.append(label(lx, 206, 'Few points: wide likelihood, so', '資料少：似然很寬，先驗把 MAP', 12, MUTED))
    body.append(label(lx, 223, 'the prior pulls MAP toward 0.', '往原點 0 拉近。', 12, MUTED))
    body.append(label(lx, 246, 'More data: likelihood narrows', '資料多：似然收窄，資料勝出，', 12, MUTED))
    body.append(label(lx, 263, 'and MAP moves back toward ML.', 'MAP 回到 ML 附近。', 12, MUTED))

    # Divider between Panel (a) and Panel (b)
    body.append(f'<line x1="22" y1="308" x2="858" y2="308" stroke="{GRID}" stroke-width="1.2"/>')

    # --- Panel (b): Fitted degree-11 curves (ML vs MAP side by side) ---
    body.append(label(22, 334, "(b) On Part 1's degree-11 fit (12 weights, same 12 training points)",
                      '(b) 套在第 1 部分的 11 次多項式（12 個權重、同樣 12 個訓練點）', 13.5, INK, 'start', 700))

    (xt, yt), _, (xs, ys) = fit.data()
    lam = models.best_lambda()
    X2 = 2.0
    xs2 = np.linspace(-X2, X2, 500)
    fits = [(fit.fit(xt, yt, models.DEGREE), 'ML (no prior)', 'ML（無先驗）'),
            (models.fit_map(xt, yt, models.DEGREE, lam), 'MAP (Gaussian prior)', 'MAP（高斯先驗）')]
    for i, (w, en, zh) in enumerate(fits):
        ax = Axes(-X2 - 0.05, X2 + 0.05, -3.2, 3.2, 56 + i * 422, 366, 376, 184)
        cid = f'map{i}'
        body += ax.frame(xticks=(-2, -1, 0, 1, 2), yticks=(-2, 0, 2), clip_id=cid)
        for a0, a1 in ((-X2 - 0.05, -fit.X_MAX), (fit.X_MAX, X2 + 0.05)):
            (pa, pt), (pb, _) = ax.p(a0, 3.2), ax.p(a1, 3.2)
            body.append(f'<rect x="{pa:.1f}" y="{pt:.1f}" width="{pb - pa:.1f}" height="{ax.h}" fill="#ece8f6"/>')
        body += ax.dots(xs[:40], ys[:40], NEW, 2.5, hollow=True, opacity=0.75)
        body.append(ax.line(xs2, np.clip(fit.predict(w, xs2), -50, 50), MODEL, 2.6, None, 1.0, cid))
        for a, b in (ax.p(x, y) for x, y in zip(xt, yt)):
            body.append(f'<circle cx="{a:.1f}" cy="{b:.1f}" r="4.0" fill="{TRAIN}" stroke="#fff" stroke-width="1.1"/>')
        body.append(label(ax.left, 356, f'degree 11, {en}', f'11 次，{zh}', 13, INK, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 36, f'error on new points {fit.mse(w, xs, ys):.4f}',
                          f'新資料誤差 {fit.mse(w, xs, ys):.4f}', 12.5, NEW, 'start', 700))
        body.append(label(ax.left + 214, ax.top + ax.h + 36, f'largest |weight| {np.abs(w).max():.2f}',
                          f'最大 |權重| {np.abs(w).max():.2f}', 12.5, MODEL, 'start', 700))

    y = 616
    body.append(f'<circle cx="62" cy="{y - 4}" r="4.0" fill="{TRAIN}" stroke="#fff" stroke-width="1"/>')
    body.append(label(74, y, '12 training points', '12 個訓練點', 12.5, INK))
    body.append(f'<circle cx="208" cy="{y - 4}" r="2.5" fill="#fff" stroke="{NEW}" stroke-width="1.4"/>')
    body.append(label(220, y, 'new points (40 of 1000)', '新的點（1000 個裡的 40 個）', 12.5, INK))
    body.append(polyline([(426, y - 4), (452, y - 4)], MODEL, 2.6))
    body.append(label(460, y, 'fitted curve', '擬合出的曲線', 12.5, INK))
    body.append(f'<rect x="576" y="{y - 11}" width="14" height="14" fill="#ece8f6" stroke="{GRID}"/>')
    body.append(label(598, y, 'no training data here', '這裡沒有訓練資料', 12.5, INK))

    _, w_ml5, w_map5 = models.map_2d(5)
    save('map', 880, 632,
         'Two-panel figure showing ML versus MAP. Panel (a), weight space for a 2-weight line y = w0 + w1 x: '
         'likelihood contours are blue ellipses centred at ML, and the Gaussian prior is dashed orange circles '
         'centred at the origin (0, 0). With few points (n = 5), the likelihood is wide and an arrow from ML to '
         f'MAP shows the prior pulling weights toward 0, from ({w_ml5[0]:.2f}, {w_ml5[1]:.2f}) to '
         f'({w_map5[0]:.2f}, {w_map5[1]:.2f}). With more data '
         '(n = 50), the likelihood ellipses narrow and MAP moves back close to ML. Panel (b), Part 1\'s '
         'degree-11 polynomial on 12 training points: ML swings wildly with test error 1.0328 and largest weight '
         '59.38; MAP with a Gaussian prior stays smooth inside the data with test error 0.0920 and largest '
         'weight 5.73.', body)


def mix_fig():
    """Left: the data, the two fitted bumps and their sum. Right: p(right bump | x)."""
    x, _ = models.mix_data()
    w, mu, s, _ = models.em(x)[-1]
    xs = np.linspace(-5, 5, 400)
    body = []
    ax = Axes(-5, 5, 0, 0.42, 60, 46, 420, 220)
    body += ax.frame(xticks=(-4, -2, 0, 2, 4), yticks=(0, 0.1, 0.2, 0.3, 0.4), clip_id='mix0')
    counts, edges = np.histogram(x, bins=np.arange(-5, 5.01, 0.4))
    dens = counts / (len(x) * 0.4)
    for c, e in zip(dens, edges[:-1]):
        (a0, b0), (a1, b1) = ax.p(e + 0.02, c), ax.p(e + 0.38, 0)
        body.append(f'<rect x="{a0:.1f}" y="{b0:.1f}" width="{a1 - a0:.1f}" height="{b1 - b0:.1f}" fill="#c9d6ec"/>')
    total = sum(w[k] * models.gauss(xs, mu[k], s[k]) for k in range(2))
    body.append(ax.line(xs, total, MODEL, 2.8, None, 1, 'mix0'))
    body.append(label(ax.left, 28, f'{len(x)} points and the fitted mixture', f'{len(x)} 個點和擬合出的混合分布', 13.5, INK, 'start', 700))
    ax2 = Axes(-5, 5, 0, 1, 560, 46, 300, 220)
    body += ax2.frame(xticks=(-4, -2, 0, 2, 4), yticks=(0, 0.5, 1), clip_id='mix1')
    r, _ = models.responsibilities(xs, w, mu, s)
    body.append(ax2.line(xs, r[:, 1], NEW, 2.8, None, 1, 'mix1'))
    body.append(ax2.line(xs, r[:, 0], TRAIN, 2.8, None, 1, 'mix1'))
    body.append(label(ax2.left, 28, 'p(z | x): which bump, by Bayes', 'p(z | x)：用貝氏定理算哪個山峰', 13.5, INK, 'start', 700))
    for a2, txt in ((ax, ''), (ax2, '')):
        body.append(label(a2.left + a2.w / 2, a2.top + a2.h + 34, 'x', None, 12, MUTED, 'middle'))
    y = 320
    body.append(f'<rect x="60" y="{y - 11}" width="16" height="12" fill="#c9d6ec"/>')
    body.append(label(84, y, 'the data (as a density)', '資料（畫成密度）', 12.5, INK))
    body.append(polyline([(250, y - 5), (276, y - 5)], MODEL, 2.8))
    body.append(label(284, y, 'p(x), the mixture', 'p(x)，混合分布', 12.5, INK))
    body.append(polyline([(420, y - 5), (446, y - 5)], TRAIN, 2.4))
    body.append(label(454, y, 'z = left bump', 'z = 左邊的山峰', 12.5, INK))
    body.append(polyline([(580, y - 5), (606, y - 5)], NEW, 2.4))
    body.append(label(614, y, 'z = right bump', 'z = 右邊的山峰', 12.5, INK))
    save('mixture', 880, 336,
         f'Left: a histogram of {len(x)} points that form two bumps, with the fitted mixture of two Gaussians drawn over it '
         f'(weights {w[0]:.2f} and {w[1]:.2f}, means {mu[0]:.2f} and {mu[1]:.2f}). '
         'Right: the probability that a point at x came from each bump; it switches from left to right just left of x = 0.',
         body)


def _arrow(x0, y0, x1, y1, color, width=2.0, head=7.5):
    """Straight arrow from (x0, y0) to (x1, y1)."""
    ang = np.arctan2(y1 - y0, x1 - x0)
    ex, ey = x1 - (head - 1.5) * np.cos(ang), y1 - (head - 1.5) * np.sin(ang)
    tip = [(x1, y1),
           (x1 - head * np.cos(ang - 0.42), y1 - head * np.sin(ang - 0.42)),
           (x1 - head * np.cos(ang + 0.42), y1 - head * np.sin(ang + 0.42))]
    pts = ' '.join(f'{p:.1f},{q:.1f}' for p, q in tip)
    return (f'<path d="M{x0:.1f} {y0:.1f} L{ex:.1f} {ey:.1f}" stroke="{color}" stroke-width="{width}"/>\n'
            f'<polygon points="{pts}" fill="{color}"/>')


def activations_fig():
    """ReLU, sigmoid, and tanh alongside their derivatives sigma'(z)."""
    zs = np.linspace(-4.0, 4.0, 400)
    specs = [
        ('ReLU: max(0, z)', 'ReLU：max(0, z)', (-0.4, 4.2), (0, 1, 2, 3, 4),
         net.relu(zs), net.relu_grad(zs),
         'slope = 1 for z > 0, 0 for z < 0', 'z > 0 斜率是 1，z < 0 是 0', True),
        ('sigmoid: 1 / (1 + e⁻ᶻ)', 'sigmoid：1 / (1 + e⁻ᶻ)', (-0.15, 1.15), (0, 0.5, 1),
         net.sigmoid(zs), net.sigmoid_grad(zs),
         'slope ≤ 0.25, near 0 at both ends', '斜率 ≤ 0.25，兩端都趨近 0', False),
        ('tanh(z)', 'tanh(z)', (-1.2, 1.2), (-1, 0, 1),
         np.tanh(zs), net.tanh_grad(zs),
         'slope ≤ 1, near 0 at both ends', '斜率 ≤ 1，兩端都趨近 0', False),
    ]
    body = []
    for i, (en, zh, (y0, y1), yt, fz, dfz, note_en, note_zh, step) in enumerate(specs):
        ax = Axes(-4.0, 4.0, y0, y1, 46 + i * 286, 40, 246, 174)
        cid = f'act{i}'
        body += ax.frame(xticks=(-4, -2, 0, 2, 4), yticks=yt, clip_id=cid)
        # Zero reference lines slightly darker than grid
        zx, zy = ax.p(0, 0)
        body.append(f'<path d="M{zx:.1f} {ax.top} V{ax.top + ax.h}" stroke="#b8c1ce" stroke-width="1"/>')
        body.append(f'<path d="M{ax.left} {zy:.1f} H{ax.left + ax.w}" stroke="#b8c1ce" stroke-width="1"/>')
        if step:
            neg = zs < 0
            pos = zs > 0
            body.append(ax.line(zs[neg], dfz[neg], NEW, 2.0, '5 4', 0.95, cid))
            body.append(ax.line(zs[pos], dfz[pos], NEW, 2.0, '5 4', 0.95, cid))
        else:
            body.append(ax.line(zs, dfz, NEW, 2.0, '5 4', 0.95, cid))
        body.append(ax.line(zs, fz, MODEL, 2.6, None, 1.0, cid))
        body.append(label(ax.left, 26, en, zh, 13.5, INK, 'start', 700))
        body.append(label(ax.left + ax.w / 2, ax.top + ax.h + 34, 'z', None, 11.5, MUTED, 'middle'))
        body.append(label(ax.left, ax.top + ax.h + 52, note_en, note_zh, 12, MUTED, 'start'))
    y = 294
    body.append(polyline([(46, y - 4), (76, y - 4)], MODEL, 2.6))
    body.append(label(84, y, 'σ(z): activation', 'σ(z)：激活函數', 12.5, INK))
    body.append(polyline([(230, y - 4), (260, y - 4)], NEW, 2.0, '5 4'))
    body.append(label(268, y, "σ'(z): derivative (slope)", "σ'(z)：導數（斜率）", 12.5, INK))
    save('activations', 880, 308,
         'Three activation functions and their derivatives plotted for z from -4 to 4. Left, ReLU: zero for '
         'negative z, straight line y = z for positive z, with derivative 0 then 1. Middle, sigmoid: S-curve '
         'from 0 to 1, derivative peaks at 0.25 and vanishes at both ends. Right, tanh: S-curve from -1 to 1, '
         'derivative peaks at 1 and vanishes at both ends.', body)


def net3_fig():
    """Forward pass of a three-layer network: input x, two hidden layers, softmax output, and loss L."""
    body = []
    # Column centers and neuron y-positions
    cols = [
        (82, [104, 156], TRAIN, '#e3edfb', 'input', '輸入', 'a⁽⁰⁾ = x'),
        (264, [78, 130, 182], MODEL, '#efe8fd', 'layer 1 (hidden)', '第 1 層（隱藏）', 'z⁽¹⁾ → σ → a⁽¹⁾'),
        (456, [78, 130, 182], MODEL, '#efe8fd', 'layer 2 (hidden)', '第 2 層（隱藏）', 'z⁽²⁾ → σ → a⁽²⁾'),
        (648, [104, 156], NEW, '#fde8da', 'layer 3 (output)', '第 3 層（輸出）', 'z⁽³⁾ → softmax → ŷ'),
    ]
    # Connections between consecutive layers
    for (x0, ys0, *_), (x1, ys1, *_) in zip(cols, cols[1:]):
        for y0 in ys0:
            for y1 in ys1:
                body.append(f'<line x1="{x0 + 18}" y1="{y0}" x2="{x1 - 18}" y2="{y1}" stroke="#c9c5da" stroke-width="1.3"/>')
    # Matrix labels between layers
    for xmid, lbl in ((173, 'W⁽¹⁾, b⁽¹⁾'), (360, 'W⁽²⁾, b⁽²⁾'), (552, 'W⁽³⁾, b⁽³⁾')):
        body.append(f'<rect x="{xmid - 38}" y="38" width="76" height="22" rx="4" fill="#f6f4fb" stroke="#d9dfe7"/>')
        body.append(label(xmid, 53, lbl, None, 12, INK, 'middle', 700))
    # Neurons and column headers
    for cx, ys, stroke, fill, en, zh, sub in cols:
        body.append(label(cx, 26, en, zh, 12.5, INK, 'middle', 700))
        for j, cy in enumerate(ys):
            body.append(f'<circle cx="{cx}" cy="{cy}" r="16" fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
        body.append(label(cx, 222, sub, None, 12, stroke, 'middle', 700))
    # Neuron symbols inside circles
    for j, cy in enumerate(cols[0][1]):
        body.append(label(cols[0][0], cy + 4, f'x{j + 1}', None, 11.5, INK, 'middle', 700))
    for ci, sup in ((1, '⁽¹⁾'), (2, '⁽²⁾')):
        for j, cy in enumerate(cols[ci][1]):
            body.append(label(cols[ci][0], cy + 4, f'a{j + 1}{sup}', None, 10.5, INK, 'middle', 700))
    for j, cy in enumerate(cols[3][1]):
        body.append(label(cols[3][0], cy + 4, f'ŷ{j + 1}', None, 11.5, INK, 'middle', 700))
    # Arrow from output layer to loss box
    body.append(_arrow(672, 130, 742, 130, INK, 2.0, 7.5))
    body.append(f'<rect x="746" y="96" width="114" height="68" rx="6" fill="#fff" stroke="{INK}" stroke-width="1.8"/>')
    body.append(label(803, 120, 'loss L', 'loss L', 13, INK, 'middle', 700))
    body.append(f'<text x="803" y="140" font-size="12.5" fill="{MODEL}" text-anchor="middle" font-weight="700">−ln ŷ<tspan dy="3" font-size="9">c</tspan></text>')
    body.append(label(803, 156, '(cross-entropy)', '（cross-entropy）', 10.5, MUTED, 'middle'))
    # True label y arrow coming from above into loss box
    body.append(label(803, 52, 'true label y', '真實標籤 y', 11.5, MUTED, 'middle', 700))
    body.append(_arrow(803, 60, 803, 94, MUTED, 1.6, 6.5))
    # Forward pass summary bar along bottom
    body.append(f'<path d="M82 246 H803" stroke="{TRAIN}" stroke-width="1.5" stroke-dasharray="4 3"/>')
    body.append(label(442, 264,
                      'Forward pass (left → right): save every z⁽ˡ⁾ and a⁽ˡ⁾ for the backward pass',
                      '前向傳播（左 → 右）：記下每層的 z⁽ˡ⁾ 和 a⁽ˡ⁾，反向傳播時會用到',
                      12, TRAIN, 'middle', 700))
    save('net3', 880, 276,
         'Forward pass of a three-layer neural network from left to right: input vector a(0) = x passes through '
         'layer 1 (W(1), b(1), activation sigma) to produce z(1) and a(1), layer 2 (W(2), b(2), sigma) to produce '
         'z(2) and a(2), layer 3 (W(3), b(3), softmax) to produce probabilities y-hat, and finally cross-entropy '
         'loss L = -ln y-hat_c against the true label y.', body)


def backprop_flow_fig():
    """Conceptual diagram for Part 4: activations flow forward, error signal delta flows backward
    through the same weights, peeling off every weight gradient in one pass."""
    body = []
    # Band headers
    body.append(label(18, 24, 'FORWARD PASS (left → right): compute predictions, save z⁽ˡ⁾ and a⁽ˡ⁾',
                      '前向傳播（左 → 右）：算出預測值，存下每層的 z⁽ˡ⁾ 和 a⁽ˡ⁾', 11.5, TRAIN, 'start', 700))

    # Columns: input, layer 1, layer 2, layer 3, loss
    xs = [(16, 108), (168, 158), (376, 158), (584, 158), (784, 80)]
    fy, fh = 36, 76
    by, bh = 190, 98

    # Forward boxes
    fwd = [
        (xs[0], TRAIN, '#f3f7fe', 'input', '輸入', 'a⁽⁰⁾ = x'),
        (xs[1], MODEL, '#f9f6fe', 'layer 1', '第 1 層', 'z⁽¹⁾ → σ → a⁽¹⁾'),
        (xs[2], MODEL, '#f9f6fe', 'layer 2', '第 2 層', 'z⁽²⁾ → σ → a⁽²⁾'),
        (xs[3], MODEL, '#f9f6fe', 'layer 3', '第 3 層', 'z⁽³⁾ → softmax → ŷ'),
        (xs[4], INK, '#fff', 'loss L', 'loss L', None),
    ]
    for (bx, bw), stroke, fill, t_en, t_zh, eq in fwd:
        body.append(f'<rect x="{bx}" y="{fy}" width="{bw}" height="{fh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        body.append(label(bx + bw / 2, fy + 26, t_en, t_zh, 12, stroke, 'middle', 700))
        if eq is not None:
            body.append(label(bx + bw / 2, fy + 54, eq, None, 12, INK, 'middle', 700))
        else:
            body.append(f'<text x="{bx + bw / 2:.0f}" y="{fy + 54}" font-size="12" fill="{INK}" text-anchor="middle" font-weight="700">−ln ŷ<tspan dy="3" font-size="9">c</tspan></text>')

    # Forward arrows
    for idx, wlbl in ((0, 'W⁽¹⁾'), (1, 'W⁽²⁾'), (2, 'W⁽³⁾'), (3, '')):
        x0 = xs[idx][0] + xs[idx][1]
        x1 = xs[idx + 1][0]
        body.append(_arrow(x0 + 2, fy + fh / 2, x1 - 2, fy + fh / 2, TRAIN, 2.0, 7.0))
        if wlbl:
            body.append(label((x0 + x1) / 2, fy + fh / 2 - 10, wlbl, None, 11.5, TRAIN, 'middle', 700))

    # Dashed saved-state connectors from forward boxes down to backward boxes
    for idx, slbl_en, slbl_zh in ((1, 'saved z⁽¹⁾, a⁽⁰⁾', '存下 z⁽¹⁾, a⁽⁰⁾'),
                                  (2, 'saved z⁽²⁾, a⁽¹⁾', '存下 z⁽²⁾, a⁽¹⁾'),
                                  (3, 'saved a⁽²⁾', '存下 a⁽²⁾')):
        cx = xs[idx][0] + xs[idx][1] / 2
        body.append(f'<path d="M{cx:.1f} {fy + fh + 2} V{by - 4}" stroke="#b8c1ce" stroke-width="1.4" stroke-dasharray="4 3"/>')
        body.append(f'<polygon points="{cx:.1f},{by - 1} {cx - 4:.1f},{by - 8} {cx + 4:.1f},{by - 8}" fill="#b8c1ce"/>')
        body.append(halo(label(cx, 138, slbl_en, slbl_zh, 10.5, MUTED, 'middle')))

    # Backward header drawn after dashed lines with white halo so lines stay clean behind it
    body.append(halo(label(18, 174, 'BACKWARD PASS (right → left): send error signal δ back through the same weights',
                           '反向傳播（右 → 左）：誤差訊號 δ 沿著同一組權重往回傳', 11.5, NEW, 'start', 700)))

    # Turn-around connector from Loss L down into Layer 3 backward box
    cxL = xs[4][0] + xs[4][1] / 2
    body.append(f'<path d="M{cxL:.1f} {fy + fh} V{by + 36} H{xs[3][0] + xs[3][1] + 6:.1f}" fill="none" stroke="{NEW}" stroke-width="2.2"/>')
    body.append(_arrow(xs[3][0] + xs[3][1] + 10, by + 36, xs[3][0] + xs[3][1] + 2, by + 36, NEW, 2.2, 7.5))
    body.append(label(cxL - 6, 148, 'start here', '從這裡開始', 11, NEW, 'end', 700))

    # Backward boxes
    bwd = [
        (xs[1], 'layer 1: δ⁽¹⁾', '第 1 層：δ⁽¹⁾', '× slope σ′(z⁽¹⁾)', '× 斜率 σ′(z⁽¹⁾)', '∂L/∂W⁽¹⁾ = δ⁽¹⁾(a⁽⁰⁾)ᵀ'),
        (xs[2], 'layer 2: δ⁽²⁾', '第 2 層：δ⁽²⁾', '× slope σ′(z⁽²⁾)', '× 斜率 σ′(z⁽²⁾)', '∂L/∂W⁽²⁾ = δ⁽²⁾(a⁽¹⁾)ᵀ'),
        (xs[3], 'layer 3: δ⁽³⁾ = ŷ − y', '第 3 層：δ⁽³⁾ = ŷ − y', 'prediction minus truth', '預測減掉答案', '∂L/∂W⁽³⁾ = δ⁽³⁾(a⁽²⁾)ᵀ'),
    ]
    for (bx, bw), t_en, t_zh, s_en, s_zh, gtxt in bwd:
        body.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="#fff7f2" stroke="{NEW}" stroke-width="1.6"/>')
        body.append(label(bx + bw / 2, by + 24, t_en, t_zh, 11.5, NEW, 'middle', 700))
        body.append(label(bx + bw / 2, by + 46, s_en, s_zh, 11, MUTED, 'middle'))
        body.append(f'<line x1="{bx + 10}" y1="{by + 60}" x2="{bx + bw - 10}" y2="{by + 60}" stroke="#f2d5c4"/>')
        body.append(label(bx + bw / 2, by + 82, gtxt, None, 11.5, MODEL, 'middle', 700))

    # Backward arrows between layers (same weights transposed)
    for idx, wlbl in ((2, '(W⁽³⁾)ᵀ'), (1, '(W⁽²⁾)ᵀ')):
        x_right = xs[idx + 1][0]
        x_left = xs[idx][0] + xs[idx][1]
        body.append(_arrow(x_right - 2, by + 36, x_left + 2, by + 36, NEW, 2.2, 7.5))
        body.append(label((x_left + x_right) / 2, by + 23, wlbl, None, 11, NEW, 'middle', 700))
        body.append(label((x_left + x_right) / 2, by + 56, 'same W', '同一組 W', 10, MUTED, 'middle'))

    # Summary pill on far left under input
    body.append(f'<rect x="{xs[0][0]}" y="{by}" width="{xs[0][1]}" height="{bh}" rx="6" fill="#efe8fd" stroke="{MODEL}" stroke-width="1.4"/>')
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 38, '1 backward pass', '一次反向傳播', 11.5, MODEL, 'middle', 700))
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 58, '→ every ∂L/∂W', '→ 全部的 ∂L/∂W', 11.5, INK, 'middle', 700))
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 78, '(no repeated work)', '（不重複計算）', 10.5, MUTED, 'middle'))

    # Bottom caption line inside SVG
    body.append(label(440, 314,
                      'Each layer reuses the δ sent back from the layer after it and multiplies by its saved activation.',
                      '每一層都直接重用後一層傳回來的 δ，再乘上自己存下來的激活值。',
                      12, INK, 'middle', 700))
    save('backprop_flow', 880, 328,
         'Conceptual diagram of backpropagation on a three-layer network. Top row, forward pass from left to '
         'right through W(1), W(2), W(3) to loss L, saving each layer\'s z and a. Bottom row, backward pass from '
         'right to left: error signal delta(3) = y-hat minus y starts at the loss and flows backward through the '
         'same weights transposed (W(3))^T and (W(2))^T, scaled by each activation slope sigma-prime(z), while '
         'each layer peels off its weight gradient dL/dW^(l) = delta^(l) (a^(l-1))^T in a single pass.', body)


def backprop_fig():
    """Forward numbers (top) and error signals delta flowing backward (bottom) on the tiny 2->2->2->2 net."""
    x, y, params, cache, loss, grads, deltas = net.tiny_example()
    a0, z1, a1, z2, a2, z3, y_hat = [c[0] for c in cache]
    d1, d2, d3 = [d[0] for d in deltas]
    _, max_err = net.finite_diff_check(x[None, :], y[None, :], params, grads)

    def fmt2(v, sign=False):
        f = '{:+.4f}' if sign else '{:.2f}'
        return '[' + ', '.join(f.format(float(val)) for val in v) + ']'

    body = []
    # Band headers
    body.append(label(18, 24, 'FORWARD PASS (left → right): compute predictions and save z⁽ˡ⁾, a⁽ˡ⁾',
                      '前向傳播（左 → 右）：算出預測值並存下 z⁽ˡ⁾、a⁽ˡ⁾', 11.5, TRAIN, 'start', 700))
    body.append(label(18, 174, 'BACKWARD PASS (right → left): pass δ⁽ˡ⁾ back, peel off ∂L/∂W⁽ˡ⁾ = δ⁽ˡ⁾(a⁽ˡ⁻¹⁾)ᵀ',
                      '反向傳播（右 → 左）：把 δ⁽ˡ⁾ 往回傳，順手算出 ∂L/∂W⁽ˡ⁾ = δ⁽ˡ⁾(a⁽ˡ⁻¹⁾)ᵀ', 11.5, NEW, 'start', 700))

    # Column x-coordinates: x, L1, L2, L3, L (48px gap between layers so (W^(l))^T never touches borders)
    xs = [(14, 120), (160, 166), (374, 166), (588, 166), (792, 74)]

    # --- Forward boxes (y = 36..118) ---
    fy, fh = 36, 82
    fwd_boxes = [
        (xs[0], TRAIN, '#f3f7fe', 'input a⁽⁰⁾', [f'x = {fmt2(a0)}', 'y = [1, 0]']),
        (xs[1], MODEL, '#f9f6fe', 'layer 1 (ReLU)', [f'z⁽¹⁾ = {fmt2(z1)}', f'a⁽¹⁾ = {fmt2(a1)}']),
        (xs[2], MODEL, '#f9f6fe', 'layer 2 (ReLU)', [f'z⁽²⁾ = {fmt2(z2)}', f'a⁽²⁾ = {fmt2(a2)}']),
        (xs[3], MODEL, '#f9f6fe', 'layer 3 (softmax)',
         [f'z⁽³⁾ = {fmt2(z3)}', f'ŷ = [{y_hat[0]:.4f}, {y_hat[1]:.4f}]']),
        (xs[4], INK, '#fff', 'loss L', [f'{loss:.4f}', '−ln 0.4378']),
    ]
    for (bx, bw), stroke, fill, title, lines in fwd_boxes:
        body.append(f'<rect x="{bx}" y="{fy}" width="{bw}" height="{fh}" rx="6" fill="{fill}" stroke="{stroke}" stroke-width="1.6"/>')
        body.append(label(bx + bw / 2, fy + 20, title, None, 11.5, stroke, 'middle', 700))
        for k, ln in enumerate(lines):
            body.append(label(bx + bw / 2, fy + 44 + k * 21, ln, None, 11.5, INK, 'middle'))
    for idx, wlbl in ((0, 'W⁽¹⁾'), (1, 'W⁽²⁾'), (2, 'W⁽³⁾'), (3, '')):
        x0 = xs[idx][0] + xs[idx][1]
        x1 = xs[idx + 1][0]
        body.append(_arrow(x0 + 2, fy + fh / 2, x1 - 2, fy + fh / 2, TRAIN, 2.0, 7.0))
        if wlbl:
            body.append(label((x0 + x1) / 2, fy + fh / 2 - 9, wlbl, None, 11, TRAIN, 'middle', 700))

    # Downward connector from Loss to delta^(3)
    cxL = xs[4][0] + xs[4][1] / 2
    by, bh = 186, 102
    body.append(f'<path d="M{cxL:.1f} {fy + fh} V{by + 40} H{xs[3][0] + xs[3][1] + 6:.1f}" fill="none" stroke="{NEW}" stroke-width="2"/>')
    body.append(_arrow(xs[3][0] + xs[3][1] + 10, by + 40, xs[3][0] + xs[3][1] + 2, by + 40, NEW, 2.0, 7.0))
    body.append(label(cxL - 4, 149, 'start here', '從這裡開始', 11, NEW, 'end', 700))

    # --- Backward boxes (y = 186..288) ---
    bwd_boxes = [
        (xs[1], 'layer 1: δ⁽¹⁾', f'[+{d1[0]:.4f}, 0.0000]',
         'z₂⁽¹⁾ < 0 ⇒ σ′=0 (gated!)', 'z₂⁽¹⁾ < 0 ⇒ σ′=0（關掉）',
         f'∂L/∂W₁₁⁽¹⁾ = {grads[0][0, 0]:+.4f}'),
        (xs[2], 'layer 2: δ⁽²⁾', f'[{d2[0]:+.4f}, +{d2[1]:.4f}]',
         'both z⁽²⁾ > 0 ⇒ σ′=[1, 1]', 'z⁽²⁾ 都大於 0 ⇒ σ′=[1, 1]',
         f'∂L/∂W₁₁⁽²⁾ = {grads[2][0, 0]:+.4f}'),
        (xs[3], 'layer 3: δ⁽³⁾ = ŷ − y', f'[{d3[0]:+.4f}, +{d3[1]:.4f}]',
         'softmax + cross-entropy', 'softmax + cross-entropy',
         f'∂L/∂W₁₁⁽³⁾ = {grads[4][0, 0]:+.4f}'),
    ]
    for (bx, bw), title, dtxt, sub_en, sub_zh, gtxt in bwd_boxes:
        body.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="#fff7f2" stroke="{NEW}" stroke-width="1.6"/>')
        body.append(label(bx + bw / 2, by + 20, title, None, 11.5, NEW, 'middle', 700))
        body.append(label(bx + bw / 2, by + 43, dtxt, None, 12, INK, 'middle', 700))
        body.append(label(bx + bw / 2, by + 63, sub_en, sub_zh, 10.5, MUTED, 'middle'))
        body.append(f'<line x1="{bx + 10}" y1="{by + 74}" x2="{bx + bw - 10}" y2="{by + 74}" stroke="#f2d5c4"/>')
        body.append(label(bx + bw / 2, by + 91, gtxt, None, 11, MODEL, 'middle', 700))

    # Backward arrows between layer 3 -> 2 and 2 -> 1
    for idx, wlbl in ((2, '(W⁽³⁾)ᵀ'), (1, '(W⁽²⁾)ᵀ')):
        x_right = xs[idx + 1][0]
        x_left = xs[idx][0] + xs[idx][1]
        body.append(_arrow(x_right - 2, by + 40, x_left + 2, by + 40, NEW, 2.0, 7.0))
        body.append(label((x_left + x_right) / 2, by + 28, wlbl, None, 10.5, NEW, 'middle', 700))

    # Small note in left column under input x
    body.append(f'<rect x="{xs[0][0]}" y="{by}" width="{xs[0][1]}" height="{bh}" rx="6" fill="#f6f4fb" stroke="{GRID}"/>')
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 26, 'weights used:', '採用的權重：', 11, MUTED, 'middle', 700))
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 48, 'W⁽¹⁾=[[.5,-1],[-.5,.5]]', None, 9.5, INK, 'middle'))
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 66, 'W⁽²⁾=[[.5,.5],[1,-.5]]', None, 9.5, INK, 'middle'))
    body.append(label(xs[0][0] + xs[0][1] / 2, by + 84, 'W⁽³⁾=[[1,0],[-.5,1]]', None, 9.5, INK, 'middle'))

    # Bottom verification line
    body.append(label(440, 316,
                      f'Verified by finite differences in net.py: max error across all 18 parameters is {max_err:.2e}.',
                      f'已在 net.py 用有限差分驗證：全部 18 個參數的最大誤差為 {max_err:.2e}。',
                      12, INK, 'middle', 700))
    save('backprop', 880, 330,
         'Numeric forward and backward pass on a tiny 2-2-2-2 ReLU network with input [1, -0.5] and true class 0. '
         'Forward values run left to right: z(1)=[1, -0.75], a(1)=[1, 0], z(2)=[0.5, 1], a(2)=[0.5, 1], '
         'z(3)=[0.5, 0.75], y-hat=[0.4378, 0.5622], L=0.8259. Backward error signals run right to left: '
         'delta(3)=[-0.5622, +0.5622], delta(2)=[-0.8433, +0.5622], delta(1)=[+0.1405, 0] because the second '
         'layer-1 neuron has z < 0. All 18 partial derivatives match finite differences to 8.69e-11.', body)


def _contour_path(ax, xs, ys, Z, level=0.5):
    """Marching-squares contour at Z == level, returned as a single SVG path d string."""
    segs = []
    ny, nx = Z.shape
    for i in range(ny - 1):
        for j in range(nx - 1):
            v00, v10, v11, v01 = Z[i, j], Z[i, j + 1], Z[i + 1, j + 1], Z[i + 1, j]
            pts = []
            # bottom, right, top, left edges
            edges = (
                (v00, v10, xs[j], ys[i], xs[j + 1], ys[i]),
                (v10, v11, xs[j + 1], ys[i], xs[j + 1], ys[i + 1]),
                (v11, v01, xs[j + 1], ys[i + 1], xs[j], ys[i + 1]),
                (v01, v00, xs[j], ys[i + 1], xs[j], ys[i]),
            )
            for va, vb, x0, y0, x1, y1 in edges:
                if (va < level) != (vb < level):
                    t = (level - va) / (vb - va)
                    px, py = ax.p(x0 + t * (x1 - x0), y0 + t * (y1 - y0))
                    pts.append((px, py))
            if len(pts) == 2:
                segs.append(f'M{pts[0][0]:.1f} {pts[0][1]:.1f} L{pts[1][0]:.1f} {pts[1][1]:.1f}')
            elif len(pts) == 4:
                segs.append(f'M{pts[0][0]:.1f} {pts[0][1]:.1f} L{pts[1][0]:.1f} {pts[1][1]:.1f}')
                segs.append(f'M{pts[2][0]:.1f} {pts[2][1]:.1f} L{pts[3][0]:.1f} {pts[3][1]:.1f}')
    return ' '.join(segs)


def moons_fig():
    """Decision boundary on two moons: 1-layer linear model vs 3-layer ReLU network trained in numpy."""
    (xt, yt), _, (W_lin, b_lin), params, _, stats = net.moons_experiment()
    x0, x1, y0, y1 = -1.5, 2.5, -1.0, 1.5
    nx, ny = 80, 56
    gx = np.linspace(x0, x1, nx)
    gy = np.linspace(y0, y1, ny)
    XX, YY = np.meshgrid(gx, gy)
    grid = np.column_stack([XX.ravel(), YY.ravel()])

    p_lin = net.softmax(grid @ W_lin.T + b_lin)[:, 1].reshape(ny, nx)
    p_mlp = net.forward(grid, params)[0][:, 1].reshape(ny, nx)

    # 5 soft probability bands (class 0 blue -> neutral -> class 1 orange), run-length encoded per row
    bands = [
        (0.20, '#dce8fb'),
        (0.42, '#ebf2fd'),
        (0.58, '#f6f4fb'),
        (0.80, '#fdeee3'),
        (1.01, '#fbdcc6'),
    ]

    def color_idx(p):
        out = np.zeros_like(p, dtype=int)
        for k, (th, _) in enumerate(bands):
            out = np.where(p >= th, k + 1, out)
        return np.minimum(out, len(bands) - 1)

    panels = [
        (p_lin, '1 linear layer (6 weights)', '單一線性層（6 個參數）',
         f'train {100 * stats["lin_train_acc"]:.1f}% · test {100 * stats["lin_test_acc"]:.1f}% · loss {stats["lin_train_loss"]:.3f}',
         f'訓練 {100 * stats["lin_train_acc"]:.1f}% · 測試 {100 * stats["lin_test_acc"]:.1f}% · loss {stats["lin_train_loss"]:.3f}'),
        (p_mlp, '3-layer ReLU net (354 weights)', '三層 ReLU 網路（354 個參數）',
         f'train {100 * stats["mlp_train_acc"]:.1f}% · test {100 * stats["mlp_test_acc"]:.1f}% · loss {stats["mlp_train_loss"]:.3f}',
         f'訓練 {100 * stats["mlp_train_acc"]:.1f}% · 測試 {100 * stats["mlp_test_acc"]:.1f}% · loss {stats["mlp_train_loss"]:.3f}'),
    ]

    body = []
    for i, (P, en, zh, stat_en, stat_zh) in enumerate(panels):
        ax = Axes(x0, x1, y0, y1, 46 + i * 428, 44, 384, 240)
        cid = f'moon{i}'
        body.append(f'<clipPath id="{cid}"><rect x="{ax.left}" y="{ax.top}" width="{ax.w}" height="{ax.h}"/></clipPath>')
        # Shaded probability background (run-length merged per row for small SVG)
        C = color_idx(P)
        cw = ax.w / (nx - 1)
        ch = ax.h / (ny - 1)
        rects = []
        for r in range(ny - 1):
            # y in Axes goes up, so row r sits at gy[r]..gy[r+1]
            _, py_top = ax.p(x0, gy[r + 1])
            c0 = 0
            while c0 < nx - 1:
                col = C[r, c0]
                c1 = c0 + 1
                while c1 < nx - 1 and C[r, c1] == col:
                    c1 += 1
                px, _ = ax.p(gx[c0], y0)
                rects.append(f'<rect x="{px:.1f}" y="{py_top:.1f}" width="{(c1 - c0) * cw + 0.4:.1f}"'
                             f' height="{ch + 0.4:.1f}" fill="{bands[col][1]}"/>')
                c0 = c1
        body.append(f'<g clip-path="url(#{cid})">' + ''.join(rects) + '</g>')
        # Light frame ticks on top of shaded background
        body.append(f'<rect x="{ax.left}" y="{ax.top}" width="{ax.w}" height="{ax.h}" fill="none" stroke="{GRID}"/>')
        for t in (-1, 0, 1, 2):
            a, _ = ax.p(t, y0)
            body.append(label(a, ax.top + ax.h + 16, f'{t:g}', None, 11, anchor='middle'))
        for t in (-1, -0.5, 0, 0.5, 1, 1.5):
            _, b = ax.p(x0, t)
            body.append(label(ax.left - 6, b + 4, f'{t:g}', None, 11, anchor='end'))
        # Decision boundary p = 0.5
        dpath = _contour_path(ax, gx, gy, P, 0.5)
        body.append(f'<path d="{dpath}" fill="none" stroke="{INK}" stroke-width="2.2" clip-path="url(#{cid})"/>')
        # Training points
        for cls, col in ((0, TRAIN), (1, NEW)):
            m = yt == cls
            body += ax.dots(xt[m, 0], xt[m, 1], col, 2.7, opacity=0.9)
        body.append(label(ax.left, 28, en, zh, 13.5, INK, 'start', 700))
        body.append(label(ax.left, ax.top + ax.h + 38, stat_en, stat_zh, 12.5, MODEL if i else MUTED, 'start', 700))
    y = 352
    body.append(f'<circle cx="52" cy="{y - 4}" r="3.5" fill="{TRAIN}"/>')
    body.append(label(62, y, 'class 0 (training)', '類別 0（訓練點）', 12.5, INK))
    body.append(f'<circle cx="206" cy="{y - 4}" r="3.5" fill="{NEW}"/>')
    body.append(label(216, y, 'class 1 (training)', '類別 1（訓練點）', 12.5, INK))
    body.append(polyline([(360, y - 4), (386, y - 4)], INK, 2.2))
    body.append(label(394, y, 'decision boundary (p = 0.5)', '決策邊界（p = 0.5）', 12.5, INK))
    save('moons', 880, 366,
         'Two plots of the same 240 two-moons training points, coloured by class 0 (blue) and class 1 (orange), '
         'with the shaded probability and p = 0.5 decision boundary. Left, a 1-layer linear classifier draws a '
         'straight line and reaches 86.2 percent train, 88.2 percent test accuracy. Right, a 3-layer ReLU network '
         'trained with hand-written backprop in numpy bends between the two crescents and reaches 98.8 percent '
         'train, 98.5 percent test accuracy.', body)


if __name__ == '__main__':
    overfit()
    gradient_fig()
    errors()
    bias_var()
    gauss_fig()
    bayes_fig()
    kl_fig()
    coin_fig()
    map_fig()
    mix_fig()
    activations_fig()
    net3_fig()
    backprop_flow_fig()
    backprop_fig()
    moons_fig()
    kmeans_fig()
    pca_fig()
    print('wrote out/overfit, gradient, errors, biasvar, gauss, bayes, klfit, coin, map, mixture, '
          'activations, net3, backprop_flow, backprop, moons, kmeans, pca (.svg and .page.svg)')
