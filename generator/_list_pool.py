import json, io
rows = json.load(io.open(r"D:\_____325WWW______21站\oudzoo.com\_stock_pool\pool.json", encoding="utf-8"))
for i, r in enumerate(rows):
    t = (r.get("title") or "").replace("File:", "")
    if len(t) > 88:
        t = t[:86] + "…"
    print(i, "|", t, "|", r.get("lic"), "|", "OK" if r.get("local") else "MISS")
