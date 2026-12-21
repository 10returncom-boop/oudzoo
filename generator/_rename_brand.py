# -*- coding: utf-8 -*-
import io, os
GEN = os.path.dirname(os.path.abspath(__file__))

def sub(fn, pairs):
    p = os.path.join(GEN, fn)
    s = io.open(p, encoding="utf-8").read()
    for a, b in pairs:
        n = s.count(a)
        s = s.replace(a, b)
        print(fn, n, "|", a[:40])
    io.open(p, "w", encoding="utf-8").write(s)
    print(fn, "remaining 世界沉香知識百科 =", s.count("世界沉香知識百科"))

sub("build.py", [
    ('"name": "世界沉香知識百科"', '"name": "沉香知識百科"'),
    ('"full": "Oudzoo 世界沉香知識百科"', '"full": "Oudzoo 沉香知識百科"'),
    ('"home_title": "Oudzoo 世界沉香知識百科｜', '"home_title": "Oudzoo 沉香知識百科｜'),
    ('"desc": "Oudzoo 世界沉香知識百科｜', '"desc": "Oudzoo 沉香知識百科｜'),
    ("世界沉香知識百科 · AGARWOOD", "沉香知識百科 · AGARWOOD"),
])
sub("gen_og_favicon.py", [
    ("世界沉香知識百科 · AGARWOOD ENCYCLOPEDIA", "沉香知識百科 · AGARWOOD ENCYCLOPEDIA"),
    ("世界沉香知識百科 · 最神秘的味道 · 151 篇", "沉香知識百科 · 最神秘的味道 · 151 篇"),
])
