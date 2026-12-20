# -*- coding: utf-8 -*-
import json, io, os
from PIL import Image, ImageDraw, ImageFont

POOL = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool"
rows = json.load(io.open(os.path.join(POOL, "pool.json"), encoding="utf-8"))
items = [r for r in rows if r.get("local")]

PICK = [3, 7, 10, 12, 35, 37, 43, 47, 57, 90, 95, 103, 118, 40, 54, 81]
T, COLS = 420, 4
font = ImageFont.truetype(r"C:\Windows\Fonts\msjh.ttc", 26)
rowsn = (len(PICK) + COLS - 1) // COLS
canvas = Image.new("RGB", (COLS * T, rowsn * T), "#111")
d = ImageDraw.Draw(canvas)
for k, idx in enumerate(PICK):
    im = Image.open(items[idx]["local"]).convert("RGB")
    im.thumbnail((T, T))
    x, y = (k % COLS) * T, (k // COLS) * T
    canvas.paste(im, (x + (T - im.width) // 2, y + (T - im.height) // 2))
    d.rectangle([x, y, x + 62, y + 32], fill="#000")
    d.text((x + 6, y + 2), str(idx), fill="#ffd54a", font=font)
out = os.path.join(POOL, "picks.jpg")
canvas.save(out, quality=88)
print(out, canvas.size)
for idx in PICK:
    r = items[idx]
    print(idx, "|", r["lic"], "|", r["artist"][:28], "|", r["title"][:70])
