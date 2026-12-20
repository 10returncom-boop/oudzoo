# -*- coding: utf-8 -*-
"""下載 Wikimedia Commons 可商用圖片（CC0 / CC BY / CC BY-SA）到站內。"""
import json, os, io, urllib.request

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
OUT = os.path.join(ROOT, "assets", "img", "stock")
os.makedirs(OUT, exist_ok=True)

data = json.load(io.open(os.path.join(ROOT, "generator", "_commons.json"), encoding="utf-8"))

PICK = [
    ("tree-sinensis", "Aquilaria sinensis 131507742", "白木香（A. sinensis）全株，香港。"),
    ("tree-leaves", "HK Aquilaria sinensis Leaves", "白木香葉片：橢圓、先端漸尖。"),
    ("tree-fruits", "HK Aquilaria sinensis Fruits", "白木香蒴果，成熟後開裂。"),
    ("tree-bark", "HK Aquilaria sinensis Bark", "白木香樹皮，灰白平滑。"),
    ("tree-malaccensis", "Agar Wood, Eaglewood - Indian Aloewood at Munnar (2)", "馬來沉香（A. malaccensis），印度穆納爾。"),
    ("tree-crassna", "Aquilaria crassna", "越南沉香（A. crassna）樹形。"),
    ("sapling", "Sapling Aquilaria agallocha P1140176 02", "沉香苗木，育苗階段。"),
    ("resin-infected", "Infected Agarwood Aquilaria Malaysia", "馬來西亞感染結香的原木，油脂沿傷口分布。"),
    ("kyara", "Highend Agarwood Kyara", "高階沉香（奇楠級）料塊。"),
    ("oil", "Agar Oil", "沉香精油與蒸餾成品。"),
    ("burn", "Đốt trầm hương", "沉香片煎香、煙氣上升。"),
    ("wood-specimen", "SZ Shenzhen Museum exhibit Aquilaria agallocha", "博物館藏沉香木標本。"),
]

credits = []
for name, key, cap in PICK:
    hit = None
    for d in data:
        if key.lower() in d["title"].lower():
            hit = d
            break
    if not hit:
        print("MISS", key)
        continue
    url = hit["thumb"]
    ext = ".jpg"
    path = os.path.join(OUT, name + ext)
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "oudzoo-site/1.0 (educational site)"})
        with urllib.request.urlopen(req, timeout=60) as r, open(path, "wb") as f:
            f.write(r.read())
        size = os.path.getsize(path)
        print("OK", name, size, hit["lic"], hit["artist"][:30])
        credits.append({
            "file": "/assets/img/stock/%s%s" % (name, ext),
            "title": hit["title"].replace("File:", ""),
            "artist": hit["artist"],
            "license": hit["lic"],
            "source": "https://commons.wikimedia.org/wiki/" + urllib.parse.quote(hit["title"].replace(" ", "_")),
            "caption": cap,
        })
    except Exception as e:
        print("ERR", name, e)

json.dump(credits, io.open(os.path.join(ROOT, "generator", "stock_credits.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("total", len(credits))
