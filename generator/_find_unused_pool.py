# -*- coding: utf-8 -*-
"""比對 _stock_pool / _stock_pool2 原始 JPG 與 assets/img 已轉用 WebP，找出尚未使用的素材。"""
import os, glob
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USED_DIRS = [os.path.join(ROOT, "assets", "img", "stock"), os.path.join(ROOT, "assets", "img", "stock2")]
POOLS = [os.path.join(ROOT, "_stock_pool"), os.path.join(ROOT, "_stock_pool2")]


def ahash(path, sz=8):
    im = Image.open(path).convert("L").resize((sz, sz), Image.LANCZOS)
    px = list(im.getdata())
    avg = sum(px) / len(px)
    bits = 0
    for i, p in enumerate(px):
        if p > avg:
            bits |= 1 << i
    return bits


used = []
for d in USED_DIRS:
    for p in glob.glob(os.path.join(d, "*.webp")):
        try:
            used.append((os.path.basename(p), ahash(p)))
        except Exception as ex:
            print("ERR used", p, ex)

print("已用圖:", len(used))

unused = []
for pool in POOLS:
    for p in sorted(glob.glob(os.path.join(pool, "*.jpg"))):
        try:
            h = ahash(p)
        except Exception as ex:
            print("ERR pool", p, ex)
            continue
        best = min(((bin(h ^ uh).count("1"), name) for name, uh in used), default=(99, ""))
        if best[0] > 6:
            unused.append((os.path.relpath(p, ROOT), best[0]))

print("未使用素材:", len(unused))
for p, d in unused:
    print(f"{p}\t最近距離{d}")
