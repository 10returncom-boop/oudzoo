# -*- coding: utf-8 -*-
"""把殘留的近似品牌名「世界沉香百科」也一併統一為「沉香知識百科」，讓全站只有一個品牌名。"""
import io, os

GEN = os.path.dirname(os.path.abspath(__file__))
OLD, NEW = "世界沉香百科", "沉香知識百科"
for fn in ("build.py", "content_data.py"):
    p = os.path.join(GEN, fn)
    s = io.open(p, encoding="utf-8").read()
    n = s.count(OLD)
    if n:
        io.open(p, "w", encoding="utf-8").write(s.replace(OLD, NEW))
    print(fn, n)
