# -*- coding: utf-8 -*-
"""抓 Wikimedia Commons 候選圖（可商用授權），下載到暫存池。"""
import json, io, os, urllib.request, urllib.parse

OUT = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool"
os.makedirs(OUT, exist_ok=True)
UA = {"User-Agent": "oudzoo-site/1.0 (educational)"}

CATS = [
    "Agarwood", "Aquilaria", "Aquilaria sinensis", "Aquilaria malaccensis",
    "Aquilaria crassna", "Incense", "Censer", "Prayer beads",
    "Perfume oils", "Essential oils", "Incense sticks", "Japanese incense",
    "Oud", "Agarwood oil", "Timbers", "Wood grain",
]

def api(cat, limit=40):
    u = ("https://commons.wikimedia.org/w/api.php?action=query&format=json"
         "&generator=categorymembers&gcmtitle=Category:" + urllib.parse.quote(cat) +
         "&gcmtype=file&gcmlimit=%d&prop=imageinfo"
         "&iiprop=url|extmetadata|size|mime&iiurlwidth=1600" % limit)
    req = urllib.request.Request(u, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read().decode("utf-8"))

rows = []
for cat in CATS:
    try:
        d = api(cat)
    except Exception as e:
        print("ERR", cat, e)
        continue
    pages = (d.get("query") or {}).get("pages") or {}
    for p in pages.values():
        ii = (p.get("imageinfo") or [{}])[0]
        if not ii:
            continue
        em = ii.get("extmetadata") or {}
        lic = (em.get("LicenseShortName") or {}).get("value", "")
        if not any(k in lic for k in ("CC0", "CC BY", "Public domain")):
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if ii.get("width", 0) < 1000:
            continue
        art = (em.get("Artist") or {}).get("value", "")
        import re
        art = re.sub(r"<[^>]+>", "", art).strip()
        rows.append({
            "cat": cat, "title": p["title"], "lic": lic, "artist": art,
            "w": ii["width"], "h": ii["height"], "thumb": ii["thumburl"],
            "page": ii["descriptionurl"],
        })

# 去重
seen, uniq = set(), []
for r in rows:
    if r["title"] in seen:
        continue
    seen.add(r["title"])
    uniq.append(r)

print("candidates", len(uniq))
json.dump(uniq, io.open(os.path.join(OUT, "pool.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)

for i, r in enumerate(uniq):
    fn = os.path.join(OUT, "%02d.jpg" % i)
    if os.path.exists(fn):
        continue
    try:
        req = urllib.request.Request(r["thumb"], headers=UA)
        with urllib.request.urlopen(req, timeout=60) as resp, open(fn, "wb") as f:
            f.write(resp.read())
        r["local"] = fn
    except Exception as e:
        print("DL ERR", i, e)
json.dump(uniq, io.open(os.path.join(OUT, "pool.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("downloaded", len([1 for r in uniq if r.get("local")]))
