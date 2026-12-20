import json, io, re
p = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool\pool.json"
data = json.load(io.open(p, encoding="utf-8"))
kw = ["censer", "incense", "香爐", "香炉", "smoke", "burn", "kōdō", "kodo", "ritual", "museum", "specimen", "wood", "chip", "slice", "bead", "bracelet", "oil"]
for i, d in enumerate(data):
    t = (d.get("title") or "") + " " + (d.get("caption") or "")
    if any(k.lower() in t.lower() for k in kw):
        print(i, "|", d.get("title"), "|", d.get("lic"), "|", d.get("local"))
