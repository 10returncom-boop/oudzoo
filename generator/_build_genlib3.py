# -*- coding: utf-8 -*-
import json, os, re, io, urllib.request
from PIL import Image
GEN = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(GEN)
DST = os.path.join(ROOT, "assets", "img", "stock3")
cmn = json.load(open(os.path.join(GEN, "_commons_candidates.json"), encoding="utf-8"))
inat = json.load(open(os.path.join(GEN, "_inat_candidates.json"), encoding="utf-8"))
cred = json.load(open(os.path.join(GEN, "gen_credits.json"), encoding="utf-8"))
UA = {"User-Agent": "OudzooBot/1.0 (educational)"}


def save(url, name):
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
    im = Image.open(io.BytesIO(raw)).convert("RGB")
    if im.width > 1600:
        im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
    im.save(os.path.join(DST, name + ".webp"), "WEBP", quality=82, method=6)


for slug, nd, name, cap in [
    ("agarwood-price", "souk in downtown Riyadh", "agarwood-incense-market-riyadh",
     "中東香料市場的香品攤位，乳香與沉香並列。（CC BY 2.0，Wikimedia Commons）"),
    ("agarwood-vs-sandalwood", "Petra Jordan 2", "agarwood-spice-shop-petra",
     "香料店內陳列的香木與香料，沉香與檀香常並售。（CC BY-SA 4.0，Wikimedia Commons）"),
]:
    r = next(x for x in cmn if nd.lower() in x["title"].lower())
    save(r["thumb"].replace("/1600px-", "/1280px-"), name)
    cred.append({"key": name, "file": "assets/img/stock3/%s.webp" % name, "caption": cap,
                 "title": r["title"], "artist": re.sub(r"<[^>]+>", "", r["artist"])[:80],
                 "license": r["license"], "source": r["page"], "slug": slug})
    print("OK", slug, "->", name)

rows = [x for x in inat if x["taxon"] == "Aquilaria"]
r = rows[26]
save(r["url"], "agarwood-wild-tree-name-origin")
cred.append({"key": "agarwood-wild-tree-name-origin",
             "file": "assets/img/stock3/agarwood-wild-tree-name-origin.webp",
             "caption": "沉香屬植株，中文名「沉香」即由樹脂沉水而來。（CC BY，iNaturalist）",
             "title": "iNaturalist photo %s" % r["photo_id"],
             "artist": r["artist"] or "iNaturalist 使用者",
             "license": r["license"].upper(), "source": r["page"], "slug": "agarwood-name"})
print("OK agarwood-name")
json.dump(cred, open(os.path.join(GEN, "gen_credits.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("total", len(cred))
