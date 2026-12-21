# -*- coding: utf-8 -*-
"""全站把「世界沉香知識百科」統一改為「沉香知識百科」（跳過 _存檔 備份與本腳本）。"""
import io, os

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
SKIP_DIRS = {"_存檔", "_shots", ".git", "_deploy", "_stock_pool", "_stock_pool2", ".wrangler",
             "__pycache__", "node_modules", "assets", "generator"}
OLD, NEW = "世界沉香知識百科", "沉香知識百科"

targets = [
    r"assets\js\config.js",
    r"assets\js\app.js",
    r"assets\css\style.css",
    r"generator\content_data.py",
    r"generator\build.py",
]

for rel in targets:
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        print("MISS", rel); continue
    s = io.open(p, encoding="utf-8").read()
    n = s.count(OLD)
    if not n:
        print("skip", rel); continue
    io.open(p, "w", encoding="utf-8").write(s.replace(OLD, NEW))
    print("fixed", rel, n)
