# -*- coding: utf-8 -*-
"""補充搜尋 Commons：針對「木料、雕件、珠、油、市場」等本站仍缺的題材。"""
import json, os, re, time, urllib.parse, urllib.request

GEN = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}
API = "https://commons.wikimedia.org/w/api.php"
QUERIES = ["agarwood carving", "agarwood beads", "chenxiang wood", "jinko agarwood",
           "oud wood chips", "agarwood oil bottle", "Aquilaria wood", "eaglewood",
           "agarwood market", "aloeswood", "kynam", "agarwood bracelet"]
OK = ("cc0", "public domain", "cc by", "cc-by", "pd")

out = []
for q in QUERIES:
    params = {"action": "query", "format": "json", "generator": "search",
              "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": "6", "gsrlimit": "25",
              "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": "1280"}
    url = API + "?" + urllib.parse.urlencode(params)
    try:
        data = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read())
    except Exception as ex:
        print("ERR", q, str(ex)[:50]); continue
    pages = (data.get("query") or {}).get("pages") or {}
    for pid, pg in pages.items():
        ii = (pg.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName", {}) or {}).get("value", "")
        low = lic.lower()
        if not any(k in low for k in OK) or "nc" in low or "nd" in low:
            continue
        if ii.get("width", 0) < 900 or ii.get("height", 0) < 600:
            continue
        out.append({"title": pg["title"], "thumb": ii.get("thumburl", ""),
                    "page": ii.get("descriptionurl", ""), "license": lic,
                    "artist": re.sub(r"<[^>]+>", "", (meta.get("Artist", {}) or {}).get("value", "")),
                    "desc": re.sub(r"<[^>]+>", "", (meta.get("ImageDescription", {}) or {}).get("value", ""))[:200],
                    "q": q})
    time.sleep(1.0)

seen, uniq = set(), []
for r in out:
    if r["title"] in seen:
        continue
    seen.add(r["title"])
    uniq.append(r)
json.dump(uniq, open(os.path.join(GEN, "_commons_candidates2.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("新候選", len(uniq))
for r in uniq[:60]:
    print(" ", r["q"], "|", r["title"][5:70], "|", r["license"])
