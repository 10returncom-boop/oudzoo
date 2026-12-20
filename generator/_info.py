# -*- coding: utf-8 -*-
import json, io, os
POOL = r"D:\_____325WWW______21站\oudzoo.com\_stock_pool"
rows = json.load(io.open(os.path.join(POOL, "pool.json"), encoding="utf-8"))
items = [r for r in rows if r.get("local")]
for i in (15, 16, 47, 95, 20, 23, 46, 82):
    r = items[i]
    print(i, "|", r["lic"], "|", r["artist"][:30], "|", r["title"][:75], "|", r["w"], "x", r["h"])
