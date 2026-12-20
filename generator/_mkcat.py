# -*- coding: utf-8 -*-
"""分類卡圖：置中裁切為 3:2、輸出 webp 1200x800（裁切依原授權釋出）。"""
import json, io, os
from PIL import Image

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
POOL = os.path.join(ROOT, "_stock_pool")
rows = json.load(io.open(os.path.join(POOL, "pool.json"), encoding="utf-8"))
items = [r for r in rows if r.get("local")]

# slug: (index, 垂直裁切重心 0=上 1=下, 說明)
MAP = {
    "overview": (7, 0.42, "感染結香後的橫切面，深色帶即油脂累積處（馬來西亞）。"),
    "botany": (47, 0.35, "泰國清邁的 A. crassna 成樹與林下環境。"),
    "formation": (3, 0.45, "A. crassna 樹幹上的舊傷口，樹脂自傷處滲出凝固。"),
    "origin": (54, 0.45, "產地以傳統方式調製沉香樹脂（bkhour）的實作現場。"),
    "quality": (10, 0.50, "壓製成片的沉香薄片，可觀察油脂分布與色澤。"),
    "form": (103, 0.50, "沉香珠鍊（佛珠）實物，戴佩與品香兩用。"),
    "way": (57, 0.45, "線香燃燒時的煙流，為品香最日常的形式。"),
    "appraisal": (12, 0.40, "以火直接燒測沉香碎片，觀察煙與氣味的現場做法。"),
    "industry": (81, 0.50, "市集裡的香品攤位，線香與香具並陳。"),
    "law": (16, 0.50, "沉香苗木（A. agallocha），造林與復育的起點。"),
    "culture": (40, 0.45, "十九世紀植物圖譜中的沉香屬描繪（公有領域）。"),
}

W, H = 1200, 800
credits = []
for slug, (idx, cy, cap) in MAP.items():
    r = items[idx]
    im = Image.open(r["local"]).convert("RGB")
    tr = W / H
    w, h = im.size
    if w / h > tr:                       # 太寬 → 裁左右
        nw = round(h * tr)
        cx = w // 2
        box = (cx - nw // 2, 0, cx + nw // 2, h)
    else:                                # 太高 → 裁上下（依重心）
        nh = round(w / tr)
        top = int((h - nh) * cy)
        box = (0, top, w, top + nh)
    im = im.crop(box).resize((W, H), Image.LANCZOS)
    out = os.path.join(ROOT, "assets", "img", "cat_%s.webp" % slug)
    im.save(out, "WEBP", quality=82, method=6)
    credits.append({
        "slug": slug, "file": "assets/img/cat_%s.webp" % slug, "caption": cap,
        "title": r["title"].replace("File:", ""), "artist": r["artist"],
        "license": r["lic"], "source": r["page"], "modified": True,
    })
    print("OK", slug, os.path.getsize(out), im.size, r["lic"])

json.dump(credits, io.open(os.path.join(ROOT, "generator", "cat_credits.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("total", len(credits))
