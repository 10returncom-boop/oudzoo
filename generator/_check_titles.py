# -*- coding: utf-8 -*-
"""檢查最終標題是否仍有套版／模板字樣，並列出未改寫的篇數。"""
import sys, io, os
sys.path.insert(0, r"D:\_____325WWW______21站\oudzoo.com\generator")
import content_data as C
import titles_new as T

BAN = ["小結", "概述", "實務問答", "常見問題", "結語", "總結", "延伸閱讀", "導讀",
       "完整解析", "總整理", "一次搞懂", "完整指南", "完整比較", "完整解說", "完整說明",
       "重點整理", "懶人包", "全面解析", "深度解析", "重點解析"]

bad, missing, total_h2 = [], [], 0
for a in C.A:
    ov = T.TITLES.get(a["slug"])
    if not ov:
        missing.append(a["slug"])
    h1 = (ov or {}).get("h1") or a["t"]
    for w in BAN:
        if w in h1:
            bad.append(("H1", a["slug"], h1))
    for s in (a.get("secs") or []):
        total_h2 += 1
        h = s.get("h")
        nh = None
        if ov:
            v = (ov.get("h2") or {}).get(s.get("sid"))
            nh = v[0] if isinstance(v, (list, tuple)) else v
        title = nh or h
        for w in BAN:
            if title and w in title:
                bad.append(("H2", a["slug"] + "/" + str(s.get("sid")), title))
print("篇數", len(C.A), "未改寫", len(missing), "H2 總數", total_h2)
print("命中禁用詞", len(bad))
for b in bad[:40]:
    print("  ", b[0], b[1], "|", b[2])
if missing:
    print("未改寫清單:", ", ".join(missing[:20]))
