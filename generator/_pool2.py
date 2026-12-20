# -*- coding: utf-8 -*-
import json, urllib.request, urllib.parse

API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "OudzooBot/1.0 (contact: 10return.com@gmail.com)"}


def q(params):
    params.update({"format": "json", "formatversion": "2"})
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=UA)
    return json.loads(urllib.request.urlopen(req, timeout=30).read().decode("utf-8"))


terms = ["agarwood chips", "agarwood pieces", "aloeswood chips", "agarwood slice", "aquilaria wood specimen"]
seen = set()
out = []
for t in terms:
    res = q({"action": "query", "generator": "search", "gsrsearch": "filetype:bitmap " + t,
             "gsrnamespace": "6", "gsrlimit": "20", "prop": "imageinfo",
             "iiprop": "url|size|extmetadata", "iiurlwidth": "1400"})
    for p in (res.get("query") or {}).get("pages") or []:
        ii = (p.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata") or {}
        lic = (md.get("LicenseShortName") or {}).get("value", "")
        if p["title"] in seen:
            continue
        seen.add(p["title"])
        if not any(k in lic for k in ("CC0", "CC BY", "Public domain")):
            continue
        if ii.get("width", 0) < 1200:
            continue
        art = (md.get("Artist") or {}).get("value", "")
        out.append({"title": p["title"], "lic": lic, "artist": art,
                    "url": ii.get("thumburl") or ii.get("url"), "page": ii.get("descriptionurl")})
for i, o in enumerate(out):
    print(i, "|", o["title"], "|", o["lic"], "|", o["url"])
json.dump(out, open(r"D:\_____325WWW______21站\oudzoo.com\_stock_pool\pool2.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("n=", len(out))
