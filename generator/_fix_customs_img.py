# -*- coding: utf-8 -*-
import json, os
GEN = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(GEN, "gen_credits.json")
cred = json.load(open(p, encoding="utf-8"))
before = len(cred)
# 首頁第一格是查緝文，紙箱照視覺不佳：改回沉香珠串照（與查緝品相符）
cred = [c for c in cred if c.get("slug") != "customs-seizures-2026"]
json.dump(cred, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("credits", before, "->", len(cred))
f = os.path.join(os.path.dirname(GEN), "assets", "img", "stock3", "agarwood-incense-import-cartons.webp")
if os.path.exists(f):
    os.remove(f)
    print("removed cartons image")
