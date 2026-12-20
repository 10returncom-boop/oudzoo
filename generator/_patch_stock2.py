# -*- coding: utf-8 -*-
"""在 build.py 掛上 stock2：逐篇 slug 對應圖庫 key（依文章內容），並保留舊 group 後備。"""
import io, re

P = r"D:\_____325WWW______21站\oudzoo.com\generator\build.py"
s = io.open(P, encoding="utf-8").read()

MAP = '''_STOCK_BY_SLUG = {
    "what-is-agarwood": "kyara", "agarwood-not-wood": "resin",
    "agarwood-vs-sandalwood": "chips-tray", "agarwood-name": "tree-print",
    "resin-formation": "trunk-split", "injury-resin": "crassna",
    "fungus-resin": "trunk-cut", "resin-time": "resin",
    "why-precious": "kyara", "agarwood-status": "museum-tj",
    "thymelaeaceae": "leaves", "aquilaria-genus": "leaves-plate",
    "gyrinops-genus": "malaccensis", "aquilaria-malaccensis": "malaccensis",
    "aquilaria-crassna": "crassna", "aquilaria-sinensis": "sinensis",
    "aquilaria-filaria": "leaves-plate", "aquilaria-hirta": "id-forest",
    "aquilaria-beccariana": "fruits", "agarwood-species": "fruits",
    "tree-habitat": "woods-visit", "endangered-tree": "sapling",
    "live-resin": "trunk-cut", "ripe-resin": "resin", "fallen-tree": "trunk-split",
    "water-sink": "thin-slice2", "soil-sink": "tw-soil", "sand-sink": "tw-soil2",
    "resin-kinds": "id-stand", "insect-hole": "trunk-cut", "artificial-resin": "forest-visit",
    "hui-an-system": "vn-wood", "star-island-system": "my-shop", "two-systems": "my-box",
    "vietnam-agarwood": "vn-museum", "nha-trang": "nhatrang-tower",
    "fusen-red-soil": "vn-wood", "hue-agarwood": "vn-lot-a",
    "quang-binh": "vn-lot-b", "khang-hoa": "vn-museum",
    "hainan-agarwood": "sinensis", "guangdong-agarwood": "sinensis-plate",
    "yunnan-agarwood": "leaves-plate", "taiwan-agarwood": "tw-soil",
    "cambodia-agarwood": "crassna", "laos-agarwood": "crassna",
    "myanmar-agarwood": "malaccensis", "thailand-agarwood": "th-chiangmai",
    "indonesia-agarwood": "id-forest", "kalimantan": "id-stand",
    "daraq-agarwood": "auction-lot", "manilau": "chips-tray", "aceh": "id-forest",
    "ilian-papua": "woods-visit", "malaysia-east": "my-board-a", "malaysia-west": "my-board-b",
    "brunei": "bn-sign", "india-agarwood": "in-sanchi", "bangladesh-agarwood": "in-kerala",
    "qi-nan-overview": "kyara", "white-qi-nan": "museum-lot", "green-qi-nan": "grade-board",
    "purple-qi-nan": "carving", "yellow-qi-nan": "thin-slice", "black-qi-nan": "museum-specimen",
    "sinking-grade": "thin-slice", "nine-parts-sink": "carving", "floating-grade": "chips-tray",
    "oil-content": "museum-specimen", "oil-line": "thin-slice2",
    "raw-wood": "chips-tray", "bead-material": "auction-lot", "fragments": "chips-tray",
    "agarwood-beads": "beads-mala", "buddha-beads": "beads-workshop",
    "agarwood-powder": "powder", "incense-stick": "incense-pot",
    "coil-cone": "incense-mud", "incense-pill": "kodo-tray",
    "incense-seal": "kodo-set", "incense-brand": "maki-a",
    "carving-agarwood": "carving", "agarwood-slice": "thin-slice",
    "agarwood-oil": "distill", "agarwood-paste": "oil-bottle",
    "appreciation-ways": "kodo-set", "indirect-heating": "kodo-tray",
    "electric-heating": "kodo-ritual", "direct-burn": "flame", "smell-raw": "chips-tray",
    "incense-seat": "kodo-seat", "kodo-ritual": "kodo-seat",
    "song-incense": "kodo-scroll", "japan-kodo": "maki-b",
    "religious-incense": "rope-incense", "incense-health": "powder",
    "home-incense": "incense-pot", "tea-incense": "leaves",
    "how-to-identify": "grade-board", "look-grain": "thin-slice2",
    "smell-identify": "auction-lot", "water-test": "soak", "burn-test": "flame",
    "oil-judge": "kyara", "grade-identify": "grade-board",
    "fake-agarwood": "thin-slice", "pressed-oil": "thin-slice2", "medicine-sink": "museum-specimen",
    "origin-fake": "auction-lot", "agarwood-price": "auction-lot",
    "auction-market": "auction-hk", "collection-investment": "carving",
    "buy-guide": "my-box", "certificate": "grade-board", "beginner-guide": "vn-wood",
    "storage": "my-box", "curing": "museum-specimen", "appraiser": "auction-hk",
    "cites-conservation": "forest-visit", "endangered": "sapling", "sustainable": "woods-visit",
    "trade-regulation": "my-box", "export-rule": "vn-wood",
    "agarwood-history": "tree-print", "silk-road": "hk-shop", "royal-agarwood": "maki-c",
    "agarwood-tcm": "museum-specimen", "agarwood-literature": "tree-print",
    "agarwood-zen": "kodo-seat", "modern-use": "oil-bottle",
    "incense-civilization": "kodo-scroll", "middle-east-oud": "middle-east",
    "oud-perfume": "distill", "agarwood-tea": "leaves",
    "incense-sachet": "kodo-paper", "agarwood-pillow": "powder",
    "agarwood-cultivation": "woods-visit", "gcms-analysis": "distill",
    "grading-standards": "grade-board", "bead-size-count": "beads-mala",
    "trade-contract": "auction-hk",
}

try:
    _CRED2 = {c["key"]: c for c in
              _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock2_credits.json"), encoding="utf-8"))}
except Exception:
    _CRED2 = {}

'''

anchor = "_STOCK_BY_GROUP = {"
assert anchor in s
s = s.replace(anchor, MAP + anchor, 1)

old_fn = '''def stock_figure(a, pre="../"):
    key = _STOCK_BY_GROUP.get(a.get("g"), "wood-specimen")
    c = _CREDITS.get(key)
    if not c:
        return ""
'''
new_fn = '''def stock_figure(a, pre="../"):
    c = None
    k2 = _STOCK_BY_SLUG.get(a.get("slug"))
    if k2 and k2 in _CRED2:
        c = _CRED2[k2]
    if not c:
        key = _STOCK_BY_GROUP.get(a.get("g"), "wood-specimen")
        c = _CREDITS.get(key)
    if not c:
        return ""
'''
assert old_fn in s
s = s.replace(old_fn, new_fn, 1)
io.open(P, "w", encoding="utf-8").write(s)
print("patched", "_STOCK_BY_SLUG" in s, "_CRED2" in s)
