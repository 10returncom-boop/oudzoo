# -*- coding: utf-8 -*-
"""產出「重複配圖 → 需換圖文章」清單：每張重複圖只保留最貼題的一篇，其餘列為待換。"""
import os, re, glob, json
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "articles")

fig_re = re.compile(r'<figure[^>]*>.*?</figure>', re.S | re.I)
img_re = re.compile(r'<img[^>]+src="([^"]+)"', re.I)
h1_re = re.compile(r'<h1[^>]*>(.*?)</h1>', re.S)
cat_re = re.compile(r'aria-label="麵包屑".*?</nav>', re.S)

by_img = defaultdict(list)
info = {}
for p in sorted(glob.glob(os.path.join(ART, "*.html"))):
    html = open(p, encoding="utf-8").read()
    m = re.search(r'<article[^>]*>(.*?)</article>', html, re.S)
    body = m.group(1) if m else html
    srcs = []
    for fig in fig_re.findall(body):
        for s in img_re.findall(fig):
            if "assets/img/" in s:
                srcs.append(os.path.basename(s))
    slug = os.path.basename(p).replace(".html", "")
    h1 = re.sub(r"<[^>]+>", "", h1_re.search(html).group(1)).strip() if h1_re.search(html) else slug
    crumb = re.findall(r'href="[^"]*category/[^"]*"[^>]*>([^<]+)<', html)
    info[slug] = {"title": h1, "cat": crumb[1] if len(crumb) > 1 else "", "imgs": srcs}
    for s in set(srcs):
        by_img[s].append(slug)


def score(slug, img):
    """圖名與文章標題/slug 的共同關鍵字數，越大越貼題。"""
    base = img.replace("agarwood-", "").replace(".webp", "")
    toks = [t for t in re.split(r"[-_]", base) if len(t) > 2]
    text = (slug + " " + info[slug]["title"]).lower()
    return sum(1 for t in toks if t in text)


plan = []
for img, slugs in sorted(by_img.items(), key=lambda kv: -len(kv[1])):
    if len(slugs) < 2:
        continue
    ranked = sorted(slugs, key=lambda s: (-score(s, img), s))
    keep = ranked[0]
    for s in ranked[1:]:
        plan.append({"slug": s, "title": info[s]["title"], "cat": info[s]["cat"],
                     "old": img, "keep": keep})

print("需換圖文章數:", len(plan))
json.dump(plan, open(os.path.join(ROOT, "generator", "_img_replace_plan.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
for i, r in enumerate(plan, 1):
    print(f"{i:3d} {r['slug']:32s} {r['cat']:8s} {r['title'][:30]:32s} ← {r['old']}")
