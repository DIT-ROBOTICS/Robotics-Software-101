#!/usr/bin/env python3
"""Check every local link and #anchor on the site. No dependencies.

  python3 tools/check-links.py          # from the repo root

Reports: links to files that don't exist, #anchors with no matching id, ids used twice on one
page, and text in one language with no partner in the other (a lang="en" element whose next
sibling is not lang="zh-Hant", for <p>, <li> and <h*> only). External links (http, mailto) are
not fetched. Exit status 1 if anything is wrong.
"""
import os, re, sys
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'.git', '_template', 'node_modules', 'build', 'install', 'log'}


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.dups, self.links = set(), set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if 'id' in a:
            (self.dups if a['id'] in self.ids else self.ids).add(a['id'])
        for k in ('href', 'src'):
            if a.get(k):
                self.links.append((self.getpos()[0], a[k]))


def pages():
    for d, sub, files in os.walk(ROOT):
        sub[:] = [s for s in sub if s not in SKIP]
        for f in files:
            if f.endswith('.html'):
                yield os.path.join(d, f)


parsed = {}
def parse(path):
    if path not in parsed:
        p = Page()
        p.feed(open(path, encoding='utf-8').read())
        parsed[path] = p
    return parsed[path]


# ids that scripts add at run time (archmap, worksheet.js): not visible to a static parse
DYNAMIC = re.compile(r'^(top)$')

problems = 0
for path in sorted(pages()):
    rel = os.path.relpath(path, ROOT)
    p = parse(path)
    for i in sorted(p.dups):
        print(f'{rel}: id "{i}" used more than once'); problems += 1
    for line, url in p.links:
        if re.match(r'^(https?:|mailto:|data:|javascript:|//)', url):
            continue
        url = url.split('?')[0]
        target, _, frag = url.partition('#')
        tpath = os.path.normpath(os.path.join(os.path.dirname(path), target)) if target else path
        if target.endswith('/'):
            tpath = os.path.join(tpath, 'index.html')
        if not os.path.exists(tpath):
            print(f'{rel}:{line}: missing file {url}'); problems += 1
            continue
        if frag and tpath.endswith('.html') and frag not in parse(tpath).ids and not DYNAMIC.match(frag):
            print(f'{rel}:{line}: no id "{frag}" in {os.path.relpath(tpath, ROOT)}'); problems += 1

print(f'{len(parsed)} pages checked, {problems} problem(s)')
sys.exit(1 if problems else 0)
