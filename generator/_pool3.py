# -*- coding: utf-8 -*-
import io, json, os, time, urllib.request, urllib.parse

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "OudzooBot/1.0 (contact: 10return.com@gmail.com)"}
OUT = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool2"
os.makedirs(OUT, exist_ok=True)

QUERIES = [
    "Aquilaria Vietnam", "trầm hương Khánh Hòa", "agarwood Vietnam",
    "Aquilaria sinensis Hainan", "Aquilaria sinensis plantation", "Aquilaria plantation",
    "Aquilaria Taiwan", "Aquilaria Myanmar", "Aquilaria Laos", "Aquilaria Cambodia",
    "gaharu Indonesia", "gaharu Malaysia", "Aquilaria Brunei", "Aquilaria Bangladesh",
    "Aquilaria India Assam", "kodo incense ceremony", "香道 組香",
    "agarwood market", "agarwood shop", "agarwood trade", "aloeswood",
    "agarwood oil distillation", "agarwood distillation", "agarwood chips",
    "agarwood museum specimen", "Aquilaria fruit", "Aquilaria flower",
    "incense ceremony Japan", "Chinese incense burner agarwood", "沉香 香爐",
    "agarwood grading", "agarwood beads mala", "agarwood carving",
]


def q(params):
    params.update({"format": "json", "formatversion": "2"})
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))


def ok_lic(lic):
    return any(k in lic for k in ("CC0", "CC BY", "Public domain")) and "NC" not in lic


seen, cands = set(), []
for t in QUERIES:
    try:
        res = q({"action": "query", "generator": "search", "gsrsearch": "filetype:bitmap " + t,
                 "gsrnamespace": "6", "gsrlimit": "12", "prop": "imageinfo",
                 "iiprop": "url|size|extmetadata", "iiurlwidth": "1600"})
    except Exception as ex:
        print("SEARCH ERR", t, ex)
        continue
    for p in (res.get("query") or {}).get("pages") or []:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        title = p["title"]
        if title in seen or not ok_lic(lic) or ii.get("width", 0) < 1100:
            continue
        seen.add(title)
        cands.append({"query": t, "title": title, "lic": lic,
                      "artist": (md.get("Artist") or {}).get("value", ""),
                      "desc": (md.get("ImageDescription") or {}).get("value", "")[:220],
                      "url": ii.get("thumburl") or ii.get("url"),
                      "page": ii.get("descriptionurl"), "w": ii.get("width"), "h": ii.get("height")})

print("candidates", len(cands))
kept = []
for i, c in enumerate(cands):
    fn = os.path.join(OUT, "%03d.jpg" % i)
    if os.path.exists(fn) and os.path.getsize(fn) > 20000:
        c["local"] = fn
        kept.append(c)
        continue
    try:
        req = urllib.request.Request(c["url"], headers=UA)
        open(fn, "wb").write(urllib.request.urlopen(req, timeout=60).read())
        c["local"] = fn
        kept.append(c)
        time.sleep(0.35)
    except Exception as ex:
        print("DL ERR", i, ex)
json.dump(kept, io.open(os.path.join(OUT, "pool3.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("downloaded", len(kept))
