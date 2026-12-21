# -*- coding: utf-8 -*-
"""檢查分類頁分區順序：只有 1 篇的組應排在最後。"""
import io, re, os

CAT = r"D:\_____325WWW______21站\oudzoo.com\category"
pat = re.compile(r'<section class="grp-sec" id="g-([a-z0-9]+)">.*?<h2 class="grp-h">(.*?)<span class="grp-n">(\d+) 篇</span>', re.S)
for fn in sorted(os.listdir(CAT)):
    if not fn.endswith(".html") or fn == "index.html":
        continue
    t = io.open(os.path.join(CAT, fn), encoding="utf-8").read()
    rows = [(m.group(2), int(m.group(3))) for m in pat.finditer(t)]
    if not rows:
        continue
    counts = [n for _, n in rows]
    bad = any(counts[i] == 1 and counts[i + 1] > 1 for i in range(len(counts) - 1))
    print(f"{fn:22s} {'BAD' if bad else 'ok ':3s} " + " / ".join(f"{n}({c})" for n, c in rows))
