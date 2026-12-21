# -*- coding: utf-8 -*-
"""收尾：404 頁與商城頁殘留的舊品牌字串，一律改為「沉香知識百科」。
404 的舊標題「Oudzoo 神秘的味道：世界沉香百科」同步改為新版品牌句。"""
import io, os

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
FILES = ["404.html", r"shop\index.html", r"shop\stores.json", r"shop\stores-loader.js",
         r"shop\_pay-inline.js", r"shop\robots.txt", r"shop\_headers"]
PAIRS = [
    ("Oudzoo 神秘的味道：世界沉香百科", "Oudzoo 沉香知識百科｜最神秘的味道｜最貴的木頭"),
    ("世界沉香知識百科", "沉香知識百科"),
    ("世界沉香百科", "沉香知識百科"),
]

for rel in FILES:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print("MISS", rel); continue
    try:
        s = io.open(p, encoding="utf-8").read()
    except UnicodeDecodeError:
        print("binary skip", rel); continue
    total = 0
    for a, b in PAIRS:
        n = s.count(a)
        if n:
            s = s.replace(a, b)
            total += n
    if total:
        io.open(p, "w", encoding="utf-8").write(s)
    print(rel, total)
