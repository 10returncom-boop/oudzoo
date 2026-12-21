# -*- coding: utf-8 -*-
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d = json.load(open(os.path.join(ROOT, "generator", "_commons_candidates.json"), encoding="utf-8"))
for i, r in enumerate(d):
    print(f"{i:3d} | {r['license'][:18]:18s} | {r['title'][5:78]}")
    if r["desc"]:
        print(f"      {r['desc'][:110]}")
