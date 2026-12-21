# -*- coding: utf-8 -*-
"""用 Openverse 彙整多來源（Flickr/Wikimedia/博物館…）的可用授權圖片，累積候選池。"""
import json, os, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "generator", "_openverse_candidates.json")
API = "https://api.openverse.org/v1/images/"
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}

QUERIES = [
    "agarwood", "oud wood", "aloeswood", "eaglewood", "agarwood chips", "agarwood oil",
    "agarwood tree", "Aquilaria", "kyara", "kynam", "incense ceremony", "kodo incense",
    "incense burner", "smoke incense stick", "sandalwood chips", "agarwood beads",
    "沉香", "香道",
]
LICENSES = "cc0,pdm,by,by-sa"


def q(term, page=1):
    params = {"q": term, "license": LICENSES, "page": str(page), "page_size": "40",
              "mature": "false"}
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


rows, seen = [], set()
for term in QUERIES:
    try:
        data = q(term)
    except Exception as ex:
        print("ERR", term, ex)
        time.sleep(6)
        continue
    n = 0
    for it in data.get("results", []):
        key = it.get("id")
        if key in seen:
            continue
        seen.add(key)
        w = it.get("width") or 0
        h = it.get("height") or 0
        if w < 900 or h < 600:
            continue
        rows.append({
            "q": term,
            "title": (it.get("title") or "")[:110],
            "thumb": it.get("thumbnail") or it.get("url"),
            "full": it.get("url"),
            "page": it.get("foreign_landing_url") or "",
            "license": (it.get("license") or "") + " " + (it.get("license_version") or ""),
            "artist": (it.get("creator") or "")[:100],
            "source": it.get("source") or "",
            "w": w, "h": h,
        })
        n += 1
    print(f"{term:22s} +{n}")
    time.sleep(2)

json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("Openverse 候選:", len(rows), "→", OUT)
