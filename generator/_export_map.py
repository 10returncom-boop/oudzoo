# -*- coding: utf-8 -*-
import csv, io, json, os
GEN = r"D:\_____325WWW______21站\oudzoo.com\generator"
rows = []
for name, pref in [("stock2_credits.json", "assets/img/stock2/"), ("stock_credits.json", "assets/img/stock/"), ("cat_credits.json", "assets/img/")]:
    for c in json.load(io.open(os.path.join(GEN, name), encoding="utf-8")):
        old = c.get("key") or os.path.basename(c["file"])
        rows.append([os.path.basename(c["file"]), old, c.get("caption", ""), c.get("license", ""), name])
out = os.path.join(GEN, "image_3seo_map.csv")
with io.open(out, "w", encoding="utf-8-sig", newline="") as f:
    w = csv.writer(f)
    w.writerow(["3seo檔名", "原識別碼", "圖說", "授權", "來源清單"])
    w.writerows(rows)
print("寫出", out, len(rows), "筆")
