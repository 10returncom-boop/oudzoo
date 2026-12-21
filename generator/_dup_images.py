# -*- coding: utf-8 -*-
"""只統計文章正文區（figure / stock-fig）的配圖，找出重複使用。"""
import os, re, glob
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "articles")

fig_re = re.compile(r'<figure[^>]*>.*?</figure>', re.S | re.I)
img_re = re.compile(r'<img[^>]+src="([^"]+)"', re.I)

by_img = defaultdict(set)
by_art = {}
for p in sorted(glob.glob(os.path.join(ART, "*.html"))):
    html = open(p, encoding="utf-8").read()
    m = re.search(r'<article[^>]*>(.*?)</article>', html, re.S)
    body = m.group(1) if m else html
    srcs = []
    for fig in fig_re.findall(body):
        for s in img_re.findall(fig):
            if "assets/img/" in s:
                srcs.append(os.path.basename(s))
    slug = os.path.basename(p)
    by_art[slug] = srcs
    for s in set(srcs):
        by_img[s].add(slug)

print("文章數:", len(by_art))
print("無正文配圖:", sum(1 for v in by_art.values() if not v))
rows = sorted(by_img.items(), key=lambda kv: -len(kv[1]))
multi = [(s, a) for s, a in rows if len(a) > 1]
print(f"正文圖張數 {len(rows)}；被 2 篇以上共用 {len(multi)} 張")
print("--- 重複排行 ---")
for s, a in rows[:60]:
    if len(a) < 2:
        break
    print(f"{len(a):3d}  {s}   → {', '.join(sorted(a))[:110]}")
