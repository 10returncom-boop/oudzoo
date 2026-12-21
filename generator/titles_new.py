# -*- coding: utf-8 -*-
"""彙總各批標題改寫檔 _title_XX.py（同一 slug 的 h2 會合併，不整篇覆蓋）"""
import os, glob, importlib.util

TITLES = {}
_here = os.path.dirname(os.path.abspath(__file__))


def _merge(dst, src):
    for slug, ov in src.items():
        cur = dst.setdefault(slug, {})
        if ov.get("h1"):
            cur["h1"] = ov["h1"]
        if ov.get("h2"):
            cur.setdefault("h2", {}).update(ov["h2"])


for p in sorted(glob.glob(os.path.join(_here, "_title_[0-9][0-9].py"))):
    name = "_title_" + os.path.basename(p)[7:9]
    spec = importlib.util.spec_from_file_location(name, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    _merge(TITLES, getattr(m, "T", {}))
