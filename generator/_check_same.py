# -*- coding: utf-8 -*-
"""列出「改寫後標題與原標題完全相同」的節，確認是否還有套版感。"""
import sys, re
sys.path.insert(0, r"D:\_____325WWW______21站\oudzoo.com\generator")
import content_data as C
import titles_new as T

BAN = ["小結", "概述", "實務問答", "常見問題", "結語", "總結", "導讀", "完整解析", "總整理",
       "一次搞懂", "完整指南", "完整比較", "完整解說", "完整說明", "重點整理", "懶人包",
       "全面解析", "深度解析", "重點解析"]
same, banhit = [], []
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
        old = sec.get("h") or ""
        if new and new.strip() == old.strip():
            same.append((a["slug"], sid, old))
        for b in BAN:
            if b in (new or old):
                banhit.append((a["slug"], sid, new or old))
print("與原標題相同", len(same))
for s in same:
    print("  SAME", s[0], s[1], "|", s[2])
print("禁用詞", len(banhit))
for b in banhit:
    print("  BAN", b)
