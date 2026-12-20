# -*- coding: utf-8 -*-
"""分類卡圖（第二版）：真實照片，3:2 裁切、webp 1200x800。"""
import json, io, os
from PIL import Image, ImageEnhance

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
POOL = os.path.join(ROOT, "_stock_pool")
rows = json.load(io.open(os.path.join(POOL, "pool.json"), encoding="utf-8"))
items = [r for r in rows if r.get("local")]
BY = {r.get("title"): r for r in rows if r.get("local")}
APPRAISAL = BY["File:SZ Shenzhen Museum exhibit Aquilaria agallocha 沉香木 Agilawood 沉香屬 Aquilaria Nov 2017 IX1 01.jpg"]

KYARA = {
    "title": "Highend Agarwood Kyara.jpg", "artist": "Prof. sc. gen. Stephan Alexander Peter",
    "license": "CC0", "source": "https://commons.wikimedia.org/wiki/File:Highend_Agarwood_Kyara.jpg",
    "local": os.path.join(ROOT, "assets", "img", "stock", "kyara.jpg"),
}

MAP = [
    # slug, 來源, 垂直重心, 說明
    ("overview", KYARA, 0.50, "高油脂沉香料特寫，黑色樹脂與褐色纖維交織。"),
    ("botany", items[47], 0.35, "泰國清邁的 A. crassna 成樹與林下環境。"),
    ("formation", items[7], 0.24, "感染結香後的橫切面，深色帶即油脂累積處。"),
    ("origin", items[3], 0.45, "A. crassna 樹幹上的舊傷口，樹脂自傷處滲出凝固。"),
    ("quality", items[10], 0.50, "壓製成片的沉香薄片，可觀察油脂分布與色澤。"),
    ("form", items[103], 0.50, "沉香珠鍊（佛珠）實物，戴佩與品香兩用。"),
    ("way", items[57], 0.45, "線香燃燒時的煙流，為品香最日常的形式。"),
    ("appraisal", APPRAISAL, 0.42, "博物館展出的沉香木切片與原木，可對照油脂線與色澤。"),
    ("industry", items[82], 0.45, "1914–1918 年日本製作念珠的作坊（公有領域）。"),
    ("law", items[16], 0.50, "沉香苗木（A. agallocha），造林與復育的起點。"),
    ("culture", items[40], 0.45, "十九世紀植物圖譜中的沉香屬描繪（公有領域）。"),
]

W, H = 1200, 800
credits = []
for slug, src, cy, cap in MAP:
    p = src["local"]
    im = Image.open(p if os.path.isabs(p) else os.path.join(ROOT, p)).convert("RGB")
    if slug == "appraisal":  # 展櫃全景偏雜，取左側木塊群
        w0, h0 = im.size
        im = im.crop((0, int(h0 * 0.10), int(w0 * 0.63), int(h0 * 0.97)))
        im = ImageEnhance.Brightness(im).enhance(1.12)
    tr = W / H
    w, h = im.size
    if w / h > tr:
        nw = round(h * tr)
        cx = w // 2
        box = (cx - nw // 2, 0, cx + nw // 2, h)
    else:
        nh = round(w / tr)
        top = int((h - nh) * cy)
        box = (0, top, w, top + nh)
    im = im.crop(box).resize((W, H), Image.LANCZOS)
    if slug == "way":  # 原圖偏暗，略提亮讓縮圖看得清楚
        im = ImageEnhance.Brightness(im).enhance(1.45)
        im = ImageEnhance.Contrast(im).enhance(1.10)
        im = ImageEnhance.Color(im).enhance(1.10)
    if slug == "formation":
        im = ImageEnhance.Contrast(im).enhance(1.12)
    out = os.path.join(ROOT, "assets", "img", "cat_%s.webp" % slug)
    im.save(out, "WEBP", quality=82, method=6)
    credits.append({"slug": slug, "file": "assets/img/cat_%s.webp" % slug, "caption": cap,
                    "title": src["title"], "artist": src["artist"],
                    "license": src.get("license") or src.get("lic"),
                    "source": src.get("source") or src.get("page"), "modified": True})
    print("OK", slug, os.path.getsize(out), src.get("license") or src.get("lic"))

json.dump(credits, io.open(os.path.join(ROOT, "generator", "cat_credits.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("total", len(credits))
