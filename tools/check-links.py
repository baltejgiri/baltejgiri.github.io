#!/usr/bin/env python3
"""Check a build: old URLs exist, internal links and images resolve.
Usage: check-links.py <built-site> <old-urls.txt>"""
import re, sys, pathlib, html, urllib.parse as u
out = pathlib.Path(sys.argv[1]); bad = 0
def exists(p):
    p = u.unquote(p); f = out/p.lstrip("/")
    return f.is_file() or (f/"index.html").is_file()
n = 0
for l in open(sys.argv[2]):
    n += 1; p = u.urlparse(l.strip()).path
    if not exists(p): bad += 1; print("MISSING OLD URL", p)
print("old URLs checked:", n)
pages = list(out.rglob("*.html")); links = 0
for f in pages:
    t = f.read_text(); base = "/"+str(f.parent.relative_to(out)).replace(".", "", 1)+"/"
    for a in set(re.findall(r'(?:href|src)="?([^"\s>]+)', t)):
        a = html.unescape(a)
        if a.startswith("https://baltejgiri.com"): a = a[22:] or "/"
        if re.match(r"(https?:|mailto:|data:|#|//|javascript:)", a): continue
        p = u.urljoin(base, a).split("#")[0].split("?")[0]; links += 1
        if p and not exists(p): bad += 1; print("BROKEN", f.relative_to(out), "->", a)
print("pages:", len(pages), "internal links:", links)
sys.exit(bool(bad))
