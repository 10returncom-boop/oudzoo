# -*- coding: utf-8 -*-
"""把 Commons 候選中的「沉香本體/香道/焚香」類做成 contact sheet（Censers 另案），供視覺挑圖。"""
import json, os, urllib.request, io
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_shots")
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}
rows = json.load(open(os.path.join(ROOT, "generator", "_commons_candidates.json"), encoding="utf-8"))

PRIORITY = ["Category:Agarwood", "Category:Aquilaria", "Category:Aquilaria malaccensis",
            "Category:Aquilaria sinensis", "Category:Aquilaria crassna",
            "Category:Kōdō", "Category:Incense in China", "Category:Incense",
            "Category:Thymelaeaceae"]
sel = [r for r in rows if r.get("cat") in PRIORITY]
print("候選（非 Censers）:", len(sel))

FONT = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansTC-VF.ttf", 15)
COLS, ROWS = 5, 4
CELL, PAD, LAB = 300, 8, 40
W = COLS * (CELL + PAD) + PAD
H = ROWS * (CELL + PAD + LAB) + PAD

cache = os.path.join(OUT, "_cm_cache")
os.makedirs(cache, exist_ok=True)
per = COLS * ROWS
for si in range(0, len(sel), per):
    chunk = sel[si:si + per]
    sheet = Image.new("RGB", (W, H), "#111")
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(chunk):
        cp = os.path.join(cache, f"{si + i}.jpg")
        if not os.path.exists(cp):
            try:
                req = urllib.request.Request(r["thumb"], headers=UA)
                open(cp, "wb").write(urllib.request.urlopen(req, timeout=60).read())
            except Exception as ex:
                print("dl fail", si + i, ex)
                continue
        im = Image.open(cp).convert("RGB")
        im.thumbnail((CELL, CELL), Image.LANCZOS)
        rr, cc = divmod(i, COLS)
        x = PAD + cc * (CELL + PAD)
        y = PAD + rr * (CELL + PAD + LAB)
        sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
        name = r["title"].replace("File:", "")[:34]
        d.text((x + 2, y + CELL + 2), f"{si + i} {name}", fill="#ffd479", font=FONT)
        d.text((x + 2, y + CELL + 20), r["license"][:30], fill="#8fb", font=FONT)
        if (i + 1) % 5 == 0:
            sheet.save(os.path.join(OUT, f"cm_{si // per + 1}.jpg"), quality=86)
    sheet.save(os.path.join(OUT, f"cm_{si // per + 1}.jpg"), quality=86)
    print("sheet", si // per + 1, "rows", len(chunk))
