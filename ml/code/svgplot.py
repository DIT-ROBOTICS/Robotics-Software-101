"""svgplot.py: the tiny plotting helper figures.py uses. No matplotlib: it writes SVG text by hand.

You don't need to read this file for the course. Each plot is written twice:
  out/<name>.svg       open it in a browser (English labels)
  out/<name>.page.svg  the same plot with English and Chinese labels, pasted into the worksheet
"""
import os

import numpy as np

INK, MUTED, GRID = '#0d1b2a', '#5a6779', '#d9dfe7'
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out')


def label(x, y, en, zh, size=12, fill=MUTED, anchor='start', weight=400):
    """A text in both languages; the page shows one of them."""
    a = f'x="{x:.0f}" y="{y:.0f}" font-size="{size}" fill="{fill}" text-anchor="{anchor}"'
    if weight != 400:
        a += f' font-weight="{weight}"'
    if zh is None or zh == en:
        return f'<text {a}>{en}</text>'
    return f'<text {a} lang="en">{en}</text><text {a} lang="zh-Hant">{zh}</text>'


def polyline(pts, color, width=2.0, dash=None, opacity=1.0):
    d = ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    extra = f' stroke-dasharray="{dash}"' if dash else ''
    extra += f' opacity="{opacity}"' if opacity < 1 else ''
    return (f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
            f' stroke-linejoin="round" stroke-linecap="round"{extra}/>')


def save(name, w, h, aria, body):
    """Write out/<name>.svg (English only) and out/<name>.page.svg (both languages)."""
    os.makedirs(OUT, exist_ok=True)
    head = f'<svg class="fig" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}"'
    with open(os.path.join(OUT, name + '.page.svg'), 'w') as f:
        f.write(head + '>\n' + '\n'.join(body) + '\n</svg>\n')
    with open(os.path.join(OUT, name + '.svg'), 'w') as f:
        f.write(head + ' xmlns="http://www.w3.org/2000/svg" font-family="sans-serif">\n'
                '<style>[lang="zh-Hant"] { display: none }</style>\n'
                f'<rect width="{w}" height="{h}" fill="#fff"/>\n' + '\n'.join(body) + '\n</svg>\n')


class Field:
    """Maps field metres to SVG pixels: x to the right, y up, like the map frame."""

    def __init__(self, x0, y0, x1, y1, scale, left=50, top=20):
        self.x0, self.y0, self.x1, self.y1, self.k = x0, y0, x1, y1, scale
        self.left, self.top = left, top
        self.w = (x1 - x0) * scale
        self.h = (y1 - y0) * scale

    def p(self, x, y):
        return self.left + (x - self.x0) * self.k, self.top + (self.y1 - y) * self.k

    def frame(self, step=0.5, ticks=True):
        """The plot area, a grid every `step` metres, and tick labels."""
        out = [f'<rect x="{self.left}" y="{self.top}" width="{self.w:.0f}" height="{self.h:.0f}"'
               f' fill="#fff" stroke="{GRID}"/>']
        n = round((self.x1 - self.x0) / step)
        for i in range(n + 1):
            x = self.x0 + i * step
            a, _ = self.p(x, 0)
            if 0 < i < n:
                out.append(f'<path d="M{a:.1f} {self.top} V{self.top + self.h:.0f}" stroke="{GRID}" stroke-width="1"/>')
            if ticks:
                out.append(label(a, self.top + self.h + 22, f'{x:g}', None, 11, anchor='middle'))
        n = round((self.y1 - self.y0) / step)
        for i in range(n + 1):
            y = self.y0 + i * step
            _, b = self.p(0, y)
            if 0 < i < n:
                out.append(f'<path d="M{self.left} {b:.1f} H{self.left + self.w:.0f}" stroke="{GRID}" stroke-width="1"/>')
            if ticks:
                out.append(label(self.left - 14, b + 4, f'{y:g}', None, 11, anchor='end'))
        return out


def legend(x, y, items, gap=24):
    """items: (color, en, zh, dash). Drawn as a column."""
    out = []
    for i, (color, en, zh, dash) in enumerate(items):
        yy = y + i * gap
        out.append(polyline([(x, yy - 4), (x + 26, yy - 4)], color, 3 if not dash else 2.2, dash))
        out.append(label(x + 34, yy, en, zh, 12.5, INK))
    return out


class Axes:
    """Maps data (x, y) to SVG pixels inside a box, with its own scale on each axis; y up."""

    def __init__(self, x0, x1, y0, y1, left, top, w, h, logy=False):
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1
        self.left, self.top, self.w, self.h, self.logy = left, top, w, h, logy

    def p(self, x, y):
        fy = (np.log10(y) - np.log10(self.y0)) / (np.log10(self.y1) - np.log10(self.y0)) if self.logy \
            else (y - self.y0) / (self.y1 - self.y0)
        return self.left + (x - self.x0) / (self.x1 - self.x0) * self.w, self.top + (1 - fy) * self.h

    def frame(self, xticks=(), yticks=(), clip_id=None, fmt='{:g}', tick_size=11):
        """The box, grid lines at the ticks, tick labels; and a clip path so curves stay inside."""
        out = [f'<rect x="{self.left}" y="{self.top}" width="{self.w}" height="{self.h}" fill="#fff" stroke="{GRID}"/>']
        for t in xticks:
            a, _ = self.p(t, self.y0)
            out.append(f'<path d="M{a:.1f} {self.top} V{self.top + self.h}" stroke="{GRID}"/>')
            out.append(label(a, self.top + self.h + tick_size + 5, fmt.format(t), None, tick_size, anchor='middle'))
        for t in yticks:
            _, b = self.p(self.x0, t)
            out.append(f'<path d="M{self.left} {b:.1f} H{self.left + self.w}" stroke="{GRID}"/>')
            out.append(label(self.left - 6, b + 4, fmt.format(t), None, tick_size, anchor='end'))
        if clip_id:
            out.append(f'<clipPath id="{clip_id}"><rect x="{self.left}" y="{self.top}" width="{self.w}" height="{self.h}"/></clipPath>')
        return out

    def line(self, xs, ys, color, width=2.0, dash=None, opacity=1.0, clip_id=None):
        s = polyline([self.p(x, y) for x, y in zip(xs, ys)], color, width, dash, opacity)
        return s.replace('<polyline ', f'<polyline clip-path="url(#{clip_id})" ') if clip_id else s

    def dots(self, xs, ys, color, r=3.5, hollow=False, opacity=1.0):
        fill = '#fff' if hollow else color
        op = f' opacity="{opacity}"' if opacity < 1 else ''
        return [f'<circle cx="{a:.1f}" cy="{b:.1f}" r="{r}" fill="{fill}" stroke="{color}" stroke-width="1.4"{op}/>'
                for a, b in (self.p(x, y) for x, y in zip(xs, ys))]
