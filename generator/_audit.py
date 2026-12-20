# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
import content_data, bodies_all
A = content_data.A
S = bodies_all.ALL_SECS
def cnt(slug):
    secs = S.get(slug) or []
    n = 0
    for s in secs:
        for p in s.get("paras", []):
            n += len(p)
    return n, len(secs)
from collections import defaultdict
bycat = defaultdict(list)
for a in A:
    bycat[a["c"]].append(a)
deepset = set()
try:
    import bodies_deep
    deepset = set(bodies_deep.SECS.keys())
except Exception:
    pass
for c, items in bycat.items():
    print("==", c, len(items))
    for a in items:
        n, k = cnt(a["slug"])
        flag = "DEEP" if a["slug"] in deepset else ""
        print("  %-40s %5d字 %2d節 %s" % (a["slug"], n, k, flag))
print("total", len(A))
