"""svgplot.py: the tiny plotting helper sim.py uses. No matplotlib: it writes SVG text by hand.

You don't need to read this file for the course. Each plot is written twice:
  out/<name>.svg       open it in a browser (English labels)
  out/<name>.page.svg  the same plot with English and Chinese labels, pasted into the worksheet
"""
import os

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
