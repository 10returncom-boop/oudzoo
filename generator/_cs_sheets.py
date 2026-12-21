# -*- coding: utf-8 -*-
"""Censers（香爐/香具）候選縮圖，分批輸出，供挑圖。"""
import json, os, time, urllib.request
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "_shots")
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}
rows = [r for r in json.load(open(os.path.join(ROOT, "generator", "_commons_candidates.json"), encoding="utf-8"))
        if r.get("cat") == "Category:Censers"]
print("Censers 候選:", len(rows))

FONT = ImageFont.truetype(r"C:\Windows\Fonts\NotoSansTC-VF.ttf", 14)
COLS, ROWS = 5, 4
CELL, PAD, LAB = 300, 8, 38
W = COLS * (CELL + PAD) + PAD
H = ROWS * (CELL + PAD + LAB) + PAD
cache = os.path.join(OUT, "_cs_cache")
os.makedirs(cache, exist_ok=True)
per = COLS * ROWS
start = int(os.environ.get("CS_START", "0"))
count = int(os.environ.get("CS_COUNT", "60"))
sel = rows[start:start + count]

for si in range(0, len(sel), per):
    chunk = sel[si:si + per]
    sheet = Image.new("RGB", (W, H), "#111")
    d = ImageDraw.Draw(sheet)
    for i, r in enumerate(chunk):
        idx = start + si + i
        cp = os.path.join(cache, f"{idx}.jpg")
        if not os.path.exists(cp):
            for attempt in range(3):
                try:
                    small = r["thumb"].replace("/1600px-", "/640px-").replace("/1280px-", "/640px-")
                    req = urllib.request.Request(small, headers=UA)
                    data = urllib.request.urlopen(req, timeout=60).read()
                    if len(data) < 5000:
                        raise RuntimeError("too small")
                    open(cp, "wb").write(data)
                    time.sleep(2.2)
                    break
                except Exception as ex:
                    if attempt == 2:
                        print("dl fail", idx, ex)
                    time.sleep(6)
        if not os.path.exists(cp):
            continue
        try:
            im = Image.open(cp).convert("RGB")
        except Exception as ex:
            print("bad img", idx, ex)
            os.remove(cp)
            continue
        im.thumbnail((CELL, CELL), Image.LANCZOS)
        rr, cc = divmod(i, COLS)
        x = PAD + cc * (CELL + PAD)
        y = PAD + rr * (CELL + PAD + LAB)
        sheet.paste(im, (x + (CELL - im.width) // 2, y + (CELL - im.height) // 2))
        d.text((x + 2, y + CELL + 2), f"{idx} {r['title'].replace('File:', '')[:32]}", fill="#ffd479", font=FONT)
        d.text((x + 2, y + CELL + 19), r["license"][:26], fill="#8fb", font=FONT)
    fn = os.path.join(OUT, f"cs_{start // per + si // per + 1}.jpg")
    sheet.save(fn, quality=85)
    print("sheet", fn)
