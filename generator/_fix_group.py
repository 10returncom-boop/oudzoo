# -*- coding: utf-8 -*-
"""重寫 _STOCK_BY_GROUP（先前改名時誤把 group 的 key 一起換掉，導致查不到圖而空白）。
   key = content_data.GROUPS 的 group id；value = stock 群（_CREDITS）的 3seo 檔名。
"""
import io, os, sys
sys.path.insert(0, r"D:\_____325WWW______21站\oudzoo.com\generator")
import content_data as C

p = r"D:\_____325WWW______21站\oudzoo.com\generator\build.py"
s = io.open(p, encoding="utf-8").read()

# group id → 圖片（stock 群新檔名）
G = {
    "base": "agarwood-resin-infection-cut", "resin": "agarwood-resin-infection-cut",
    "state": "agarwood-resin-infection-cut", "bury": "agarwood-kyara-resin-macro",
    "special": "agarwood-resin-infection-cut", "system": "agarwood-wood-specimen-board",
    "thymel": "agarwood-sinensis-tree-stand", "species": "agarwood-malaccensis-tree-stand",
    "habitat": "agarwood-seedling-planting", "value": "agarwood-kyara-resin-macro",
    "qinan": "agarwood-kyara-resin-macro", "sinking": "agarwood-kyara-resin-macro",
    "oil": "agarwood-oil-extraction-closeup", "raw": "agarwood-wood-specimen-board",
    "beads": "agarwood-wood-specimen-board", "keep": "agarwood-wood-specimen-board",
    "vietnam": "agarwood-crassna-tree-stand", "china": "agarwood-sinensis-tree-stand",
    "indochina": "agarwood-crassna-tree-stand", "indonesia": "agarwood-malaccensis-tree-stand",
    "malaysia": "agarwood-malaccensis-tree-stand", "others": "agarwood-leaves-macro",
    "incense": "agarwood-burning-flame-test", "method": "agarwood-burning-flame-test",
    "kodo": "agarwood-burning-flame-test", "craft": "agarwood-wood-specimen-board",
    "apply": "agarwood-burning-flame-test", "fake": "agarwood-resin-infection-cut",
    "identify": "agarwood-leaves-macro", "buy": "agarwood-wood-specimen-board",
    "market": "agarwood-kyara-resin-macro", "industry": "agarwood-wood-specimen-board",
    "law": "agarwood-sinensis-tree-stand", "conserve": "agarwood-seedling-planting",
    "history": "agarwood-wood-specimen-board", "culture": "agarwood-burning-flame-test",
    "culture2": "agarwood-burning-flame-test",
    # 2026 時事文新增的 group
    "policy": "agarwood-malaysia-shop-signboard", "market2": "agarwood-hongkong-auction-preview",
    "science": "agarwood-grading-display-board", "supply": "agarwood-seedling-nursery",
}

# 檢查 group id 是否都存在於 GROUPS
missing = [k for k in G if k not in C.GROUPS]
if missing:
    print("警告：這些 group id 不在 content_data.GROUPS：", missing)

lines = ["_STOCK_BY_GROUP = {"]
row = []
for k, v in G.items():
    row.append('"%s": "%s"' % (k, v))
    if len(row) == 3:
        lines.append("    " + ", ".join(row) + ",")
        row = []
if row:
    lines.append("    " + ", ".join(row) + ",")
lines.append("}")
newblk = "\n".join(lines) + "\n"

i = s.index("_STOCK_BY_GROUP = {")
j = s.index("\n}\n", i) + 3
s = s[:i] + newblk + s[j:]

# art_credit 加保險：查不到就退回第一筆，不讓卡片與文章失去配圖
old = '''    key = _STOCK_BY_GROUP.get(a.get("g"), "agarwood-wood-specimen-board")
    return _CREDITS.get(key)'''
new = '''    key = _STOCK_BY_GROUP.get(a.get("g"), "agarwood-wood-specimen-board")
    c = _CREDITS.get(key)
    if c:
        return c
    return next(iter(_CREDITS.values()), None)'''
if old in s:
    s = s.replace(old, new)
    print("art_credit 已加 fallback")
else:
    print("注意：art_credit 樣式不同，請人工確認")

io.open(p, "w", encoding="utf-8").write(s)
print("_STOCK_BY_GROUP 重寫完成，共", len(G), "個 group")
