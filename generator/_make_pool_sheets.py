# -*- coding: utf-8 -*-
"""把未使用素材拼成 contact sheet，方便逐一辨識主題。"""
import os, glob, json
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_shots")
os.makedirs(OUT, exist_ok=True)
FONT = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansTC-VF.ttf", 20)

paths = []
for p in json.load(open(os.path.join(ROOT, "generator", "_unused_pool.json"), encoding="utf-8")):
    paths.append(os.path.join(ROOT, p))

COLS, ROWS = 5, 4
CELL, PAD, LAB = 300, 8, 26
W = COLS * (CELL + PAD) + PAD
H = ROWS * (CELL + PAD + LAB) + PAD

per = COLS * ROWS
sheets = []
for si in range(0, len(paths), per):
    chunk = paths[si:si + per]
    sheet = Image.new("RGB", (W, H), "#111")
    d = ImageDraw.Draw(sheet)
    for i, p in enumerate(chunk):
        r, c = divmod(i, COLS)
        x = PAD + c * (CELL + PAD)
        y = PAD + r * (CELL + PAD + LAB)
        try:
            im = Image.open(p).convert("RGB")
            im.thumbnail((CELL, CELL), Image.LANCZOS)
            sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
        except Exception:
            pass
        label = f"{si + i:03d} {os.path.basename(os.path.dirname(p))[-1]}/{os.path.basename(p)}"
        d.text((x + 2, y + CELL + 3), label, fill="#ffd479", font=FONT)
    fn = os.path.join(OUT, f"pool_{si // per + 1}.jpg")
    sheet.save(fn, quality=88)
    sheets.append(fn)

print("sheets:", len(sheets), "images:", len(paths))
for s in sheets:
    print(s)
