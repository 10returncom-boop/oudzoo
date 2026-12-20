# -*- coding: utf-8 -*-
"""產生候選總表（4 欄，每格標編號＋查詢詞）。"""
import io, json, os
from PIL import Image, ImageDraw

POOL = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool2"
rows = json.load(io.open(os.path.join(POOL, "pool3.json"), encoding="utf-8"))
CELL_W, CELL_H, PAD, COLS = 320, 250, 8, 4
for page in range(0, len(rows), 24):
    chunk = rows[page:page + 24]
    n = len(chunk)
    r = (n + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * (CELL_W + PAD) + PAD, r * (CELL_H + PAD + 18) + PAD), "white")
    d = ImageDraw.Draw(sheet)
    for k, c in enumerate(chunk):
        try:
            im = Image.open(c["local"]).convert("RGB")
        except Exception:
            continue
        im.thumbnail((CELL_W, CELL_H))
        x = PAD + (k % COLS) * (CELL_W + PAD)
        y = PAD + (k // COLS) * (CELL_H + PAD + 18)
        sheet.paste(im, (x + (CELL_W - im.size[0]) // 2, y))
        d.text((x + 2, y + CELL_H + 2), "%d %s" % (page + k, c["query"][:34]), fill="black")
    out = os.path.join(POOL, "sheet_%d.jpg" % (page // 24 + 1))
    sheet.save(out, quality=88)
    print("ok", out, sheet.size)
