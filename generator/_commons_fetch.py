# -*- coding: utf-8 -*-
"""從 Wikimedia Commons 搜尋可用圖片（只留 CC BY / CC BY-SA / CC0 / PD），輸出候選清單。"""
import json, os, sys, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia; contact: site owner)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

QUERIES = [
    "agarwood", "Aquilaria", "aloeswood", "eaglewood", "oud wood", "agarwood chips",
    "agarwood oil", "agarwood incense", "kodo incense ceremony", "Aquilaria malaccensis",
    "Aquilaria sinensis", "Aquilaria crassna", "Gyrinops", "agarwood plantation",
    "agarwood tree", "agarwood carving", "agarwood beads", "沉香", "香道", "沈香",
    "Aquilaria leaves", "agarwood distillation", "agarwood museum",
]
GOOD = ("cc by", "cc-by", "cc0", "public domain", "cc by-sa", "pd")


def fetch(q, limit=40):
    params = {
        "action": "query", "format": "json", "generator": "search",
        "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": "6", "gsrlimit": str(limit),
        "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": "1600",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        data = json.load(r)
    out = []
    for p in (data.get("query", {}).get("pages", {}) or {}).values():
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = (meta.get("LicenseShortName", {}).get("value") or "").strip()
        if not any(g in lic.lower() for g in GOOD):
            continue
        w, h = ii.get("width", 0), ii.get("height", 0)
        if w < 900 or h < 600:
            continue
        out.append({
            "q": q,
            "title": p.get("title", ""),
            "thumb": ii.get("thumburl") or ii.get("url"),
            "page": ii.get("descriptionurl", ""),
            "license": lic,
            "artist": (meta.get("Artist", {}).get("value") or "").replace("\n", " ")[:120],
            "desc": (meta.get("ImageDescription", {}).get("value") or "").replace("\n", " ")[:200],
            "w": w, "h": h,
        })
    return out


all_rows, seen = [], set()
for q in QUERIES:
    try:
        rows = fetch(q)
    except Exception as ex:
        print("ERR", q, ex)
        continue
    new = 0
    for r in rows:
        if r["title"] in seen:
            continue
        seen.add(r["title"])
        all_rows.append(r)
        new += 1
    print(f"{q:28s} +{new}")

path = os.path.join(ROOT, "generator", "_commons_candidates.json")
json.dump(all_rows, open(path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("總候選:", len(all_rows), "→", path)
