# -*- coding: utf-8 -*-
"""第三輪：把 3~4 篇共用的木料類圖換成不同張授權真圖，把重複壓到每張最多 2 篇。"""
import json, os, re, io, urllib.request
from PIL import Image

GEN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(GEN)
DST = os.path.join(ROOT, "assets", "img", "stock3")
cmn = json.load(open(os.path.join(GEN, "_commons_candidates.json"), encoding="utf-8"))
cred = json.load(open(os.path.join(GEN, "gen_credits.json"), encoding="utf-8"))
UA = {"User-Agent": "OudzooBot/1.0 (educational)"}


def pick(needle, n=0):
    rows = [x for x in cmn if needle.lower() in x["title"].lower()]
    return rows[n]


def save(url, name):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(os.path.join(DST, name + ".webp"), "WEBP", quality=82, method=6)


JOBS = [
    ("oil-judge", "Indian Aloewood", 0, "agarwood-botanic-garden-wood-a",
     "植物園標本園中的沉香木（A. malaccensis），斷面可見油脂。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("qi-nan-overview", "Indian Aloewood", 1, "agarwood-botanic-garden-wood-b",
     "沉香木標本，心材與邊材交界清楚。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("why-precious", "Indian Aloewood", 2, "agarwood-botanic-garden-wood-c",
     "沉香木標本側面，油脂分布不均。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("black-qi-nan", "Indian Aloewood", 3, "agarwood-botanic-garden-wood-d",
     "沉香木標本近照，深色油脂帶。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("raw-wood", "Kayu Gaharu (2)", 0, "agarwood-kayu-gaharu-logs",
     "沉香原木（Kayu Gaharu），尚未分級挑選。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("nine-parts-sink", "Renaissance Harbour View", 0, "agarwood-carved-display-a",
     "沉香木雕展示件，酒店大廳陳設。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("purple-qi-nan", "Renaissance Harbour View", 1, "agarwood-carved-display-b",
     "沉香木雕件，紋理與雕工並陳。（CC BY-SA 4.0，Wikimedia Commons）"),
    ("sinking-grade", "Renaissance Harbour View", 2, "agarwood-carved-display-c",
     "沉香木雕件近照，油脂線走向清楚。（CC BY-SA 4.0，Wikimedia Commons）"),
]

for slug, nd, n, name, cap in JOBS:
    try:
        r = pick(nd, n)
    except IndexError:
        print("MISS", slug, nd, n); continue
    url = r["thumb"].replace("/1600px-", "/1280px-")
    save(url, name)
    cred.append({"key": name, "file": "assets/img/stock3/%s.webp" % name, "caption": cap,
                 "title": r["title"], "artist": re.sub(r"<[^>]+>", "", r["artist"])[:80],
                 "license": r["license"], "source": r["page"], "slug": slug})
    print("OK", slug, "->", name)

json.dump(cred, open(os.path.join(GEN, "gen_credits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", len(cred))
