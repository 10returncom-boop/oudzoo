# -*- coding: utf-8 -*-
import json, io, os
from PIL import Image, ImageDraw, ImageFont

POOL = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool"
rows = json.load(io.open(os.path.join(POOL, "pool.json"), encoding="utf-8"))
items = [r for r in rows if r.get("local")]

TH, COLS, PER = 200, 8, 64
font = None
for cand in (r"C:\Windows\Fonts\msjh.ttc", r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\arial.ttf"):
    if os.path.exists(cand):
        try:
            font = ImageFont.truetype(cand, 18)
            break
        except Exception:
            pass

for sheet in range(0, len(items), PER):
    chunk = items[sheet:sheet + PER]
    rowsn = (len(chunk) + COLS - 1) // COLS
    W, H = COLS * TH, rowsn * TH
    canvas = Image.new("RGB", (W, H), "#111")
    d = ImageDraw.Draw(canvas)
    for k, r in enumerate(chunk):
        try:
            im = Image.open(r["local"]).convert("RGB")
        except Exception:
            continue
        im.thumbnail((TH, TH))
        x, y = (k % COLS) * TH, (k // COLS) * TH
        canvas.paste(im, (x + (TH - im.width) // 2, y + (TH - im.height) // 2))
        idx = sheet + k
        d.rectangle([x, y, x + 44, y + 24], fill="#000")
        d.text((x + 4, y + 2), str(idx), fill="#ffd54a", font=font)
    out = os.path.join(POOL, "sheet_%d.jpg" % (sheet // PER + 1))
    canvas.save(out, quality=86)
    print(out, canvas.size)
