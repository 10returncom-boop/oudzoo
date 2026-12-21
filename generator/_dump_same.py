# -*- coding: utf-8 -*-
"""匯出「改寫後仍與原標題相同」的 H2 清單與首句，供第二輪重寫。"""
import sys, io
sys.path.insert(0, r"D:\_____325WWW______21站\oudzoo.com\generator")
import content_data as C
import titles_new as T

rows = []
for a in C.A:
    ov = T.TITLES.get(a["slug"], {})
    used = {}
    for sec in a.get("secs") or []:
        sid = sec.get("sid")
        new = ov.get("h2", {}).get(sid)
        if isinstance(new, (list, tuple)):
            i = used.get(sid, 0)
            new = new[i] if i < len(new) else None
            used[sid] = i + 1
        old = (sec.get("h") or "").strip()
        if not new or new.strip() != old:
            continue
        paras = sec.get("paras") or []
        first = (paras[0] if paras else "").strip()[:70]
        rows.append((a["slug"], sid, old, first))

print("總計", len(rows))
half = (len(rows) + 1) // 2
for idx, part in enumerate((rows[:half], rows[half:]), 1):
    buf = []
    for slug, sid, old, first in part:
        buf.append("%s\t%s\t%s\t%s" % (slug, sid, old, first))
    io.open(r"D:\_____325WWW______21站\oudzoo.com\generator\_same_%02d.txt" % idx, "w", encoding="utf-8").write("\n".join(buf))
    print("寫出 _same_%02d.txt" % idx, len(part))
