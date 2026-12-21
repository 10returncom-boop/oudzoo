# -*- coding: utf-8 -*-
"""匯出所有文章的 H1 與 H2（含首句摘要），供標題改寫。"""
import io, os, re, sys
sys.path.insert(0, r"D:\_____325WWW______21站\oudzoo.com\generator")
import content_data as C

OUT = r"D:\_____325WWW______21站\oudzoo.com\generator"
lines = []
for i, a in enumerate(C.A):
    secs = a.get("secs") or []
    h2 = []
    for s in secs:
        if s.get("sid") == "overview":
            continue
        paras = s.get("paras") or []
        first = re.sub(r"<[^>]+>", "", paras[0]) if paras else ""
        h2.append("    [%s] %s || %s" % (s.get("sid"), s.get("h"), first[:48]))
    lines.append("### %02d %s | %s\n  H1: %s\n%s" % (i + 1, a["c"], a["slug"], a["t"], "\n".join(h2)))
for n in range(0, len(lines), 25):
    p = os.path.join(OUT, "_titles_%02d.txt" % (n // 25 + 1))
    io.open(p, "w", encoding="utf-8").write("\n".join(lines[n:n + 25]))
    print(p)
print("articles", len(lines))
