# -*- coding: utf-8 -*-
"""比對 titles 的 sid 是否對得上真實 secs；列出未覆蓋與多餘。"""
import sys
sys.path.insert(0, r"D:\_____325WWW______21站\oudzoo.com\generator")
import content_data as C
import titles_new as T

miss, extra = [], []
for a in C.A:
    ov = T.TITLES.get(a["slug"], {})
    h2 = ov.get("h2", {})
    real = []
    for s in (a.get("secs") or []):
        real.append(s.get("sid"))
    from collections import Counter
    rc = Counter(real)
    for sid, n in rc.items():
        v = h2.get(sid)
        if v is None:
            miss.append((a["slug"], sid, n))
        elif isinstance(v, (list, tuple)) and len(v) < n:
            miss.append((a["slug"], sid, "list %d < %d" % (len(v), n)))
    for k in h2:
        if k not in rc:
            extra.append((a["slug"], k))
print("未覆蓋", len(miss))
for m in miss:
    print("  MISS", m)
print("多餘 key", len(extra))
for e in extra:
    print("  EXTRA", e)
