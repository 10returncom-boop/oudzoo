# -*- coding: utf-8 -*-
"""抓 Wikimedia Commons 分類下的檔案（比搜尋更完整），只留可用授權，累積候選池。"""
import json, os, time, urllib.parse, urllib.request

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "generator", "_commons_candidates.json")

CATS = [
    "Category:Agarwood", "Category:Aquilaria", "Category:Aquilaria malaccensis",
    "Category:Aquilaria sinensis", "Category:Aquilaria crassna", "Category:Gyrinops",
    "Category:Agarwood oil", "Category:Kōdō", "Category:Incense", "Category:Incense in China",
    "Category:Incense in Japan", "Category:Censers", "Category:Thymelaeaceae",
    "Category:Aquilaria agallocha", "Category:Aquilaria filaria", "Category:Aquilaria beccariana",
]
GOOD = ("cc by", "cc-by", "cc0", "public domain", "cc by-sa", "pd")


def api(params):
    params.update({"action": "query", "format": "json"})
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)
        except Exception as ex:
            if attempt == 3:
                raise
            time.sleep(5 + attempt * 5)


def members(cat):
    data = api({"list": "categorymembers", "cmtitle": cat, "cmtype": "file", "cmlimit": "200"})
    return [m["title"] for m in data.get("query", {}).get("categorymembers", [])]


def infos(titles):
    out = []
    for i in range(0, len(titles), 40):
        chunk = titles[i:i + 40]
        data = api({"titles": "|".join(chunk), "prop": "imageinfo",
                    "iiprop": "url|size|extmetadata", "iiurlwidth": "1600"})
        for p in data.get("query", {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            meta = ii.get("extmetadata", {})
            lic = (meta.get("LicenseShortName", {}).get("value") or "").strip()
            if not any(g in lic.lower() for g in GOOD):
                continue
            if ii.get("width", 0) < 900 or ii.get("height", 0) < 600:
                continue
            out.append({
                "cat": "",
                "title": p.get("title", ""),
                "thumb": ii.get("thumburl") or ii.get("url"),
                "page": ii.get("descriptionurl", ""),
                "license": lic,
                "artist": (meta.get("Artist", {}).get("value") or "").replace("\n", " ")[:140],
                "desc": (meta.get("ImageDescription", {}).get("value") or "").replace("\n", " ")[:220],
                "w": ii.get("width", 0), "h": ii.get("height", 0),
            })
        time.sleep(3)
    return out


rows = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else []
seen = {r["title"] for r in rows}
added = 0
for cat in CATS:
    try:
        titles = members(cat)
        time.sleep(2)
        got = infos([t for t in titles if t not in seen])
        for r in got:
            r["cat"] = cat
        rows.extend(got)
        seen.update(r["title"] for r in got)
        added += len(got)
        print(f"{cat:34s} members={len(titles):3d} usable+{len(got)}")
    except Exception as ex:
        print("ERR", cat, ex)

json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("候選總數:", len(rows), "本次新增:", added)
