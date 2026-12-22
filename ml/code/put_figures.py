"""Copy the figures from out/*.page.svg into ../index.html, replacing the inline <svg> with the same aria-label.

Run after figures.py:  python3 figures.py && python3 put_figures.py
"""
import glob
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, '..', 'index.html')

html = open(PAGE).read()
for path in sorted(glob.glob(os.path.join(HERE, 'out', '*.page.svg'))):
    svg = open(path).read().strip()
    aria = re.search(r'aria-label="([^"]*)"', svg).group(1)
    pat = re.compile(r'<svg class="fig" viewBox="[^"]*" role="img" aria-label="' + re.escape(aria) + r'">.*?</svg>', re.S)
    html, n = pat.subn(lambda m: svg, html)
    print(f'{os.path.basename(path)}: {"replaced" if n else "NOT FOUND"}')
open(PAGE, 'w').write(html)
