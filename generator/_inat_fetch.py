# -*- coding: utf-8 -*-
"""從 iNaturalist 抓 Aquilaria / Gyrinops 的可用授權照片（cc0 / cc-by / cc-by-sa）。"""
import json, os, time, urllib.parse, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "generator", "_inat_candidates.json")
API = "https://api.inaturalist.org/v1/observations"
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}
TAXA = ["Aquilaria", "Aquilaria malaccensis", "Aquilaria sinensis", "Aquilaria crassna",
        "Aquilaria filaria", "Aquilaria beccariana", "Aquilaria hirta", "Aquilaria yunnanensis",
        "Gyrinops", "Gyrinops versteegii", "Aquilaria agallocha", "Aquilaria baillonii"]
OK = {"cc0", "cc-by", "cc-by-sa"}

rows, seen = [], set()
for taxon in TAXA:
    for page in (1, 2):
        params = {"taxon_name": taxon, "photos": "true", "per_page": "50", "page": str(page),
                  "photo_license": "cc0,cc-by,cc-by-sa", "order_by": "votes"}
        url = API + "?" + urllib.parse.urlencode(params)
        try:
            req = urllib.request.Request(url, headers=UA)
            data = json.load(urllib.request.urlopen(req, timeout=60))
        except Exception as ex:
            print("ERR", taxon, page, ex)
            break
        n = 0
        for o in data.get("results", []):
            for ph in o.get("photos", []):
                lic = (ph.get("license_code") or "").lower()
                if lic not in OK:
                    continue
                key = ph.get("id")
                if key in seen:
                    continue
                seen.add(key)
                u = ph.get("url") or ""
                if not u:
                    continue
                big = u.replace("square", "large")
                rows.append({
                    "taxon": taxon,
                    "photo_id": key,
                    "url": big,
                    "page": f"https://www.inaturalist.org/observations/{o.get('id')}",
                    "license": lic,
                    "artist": (ph.get("attribution") or "")[:140],
                    "place": (o.get("place_guess") or "")[:90],
                    "quality": o.get("quality_grade", ""),
                })
                n += 1
        print(f"{taxon:26s} p{page} +{n}")
        time.sleep(1.2)

json.dump(rows, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("iNaturalist 候選:", len(rows))
