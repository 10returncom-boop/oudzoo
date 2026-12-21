# -*- coding: utf-8 -*-
"""把站上圖片改為 3seo 檔名（語意化英文關鍵字），並將非 WebP 轉成 WebP。
同步更新：stock_credits.json / stock2_credits.json / cat_credits.json / generator/build.py
"""
import io, json, os, re
from PIL import Image

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
IMG = os.path.join(ROOT, "assets", "img")
OG = os.path.join(ROOT, "assets", "og")
GEN = os.path.join(ROOT, "generator")

# ---- stock2（62 個 key → 3seo 名稱，不含副檔名）----
MAP2 = {
    "vn-wood": "agarwood-vietnam-wood-lot",
    "vn-museum": "agarwood-vietnam-khanhhoa-museum",
    "nhatrang-tower": "agarwood-nhatrang-tower-landmark",
    "vn-lot-a": "agarwood-vietnam-display-lot",
    "vn-lot-b": "agarwood-vietnam-resin-cross-section",
    "id-forest": "agarwood-indonesia-forest-search",
    "my-board-a": "agarwood-malaysia-matang-signboard",
    "my-board-b": "agarwood-malaysia-plantation-signboard",
    "bn-sign": "agarwood-brunei-arboretum-sign",
    "id-stand": "agarwood-indonesia-andaman-display",
    "my-box": "agarwood-malaysia-chip-display-box",
    "my-shop": "agarwood-malaysia-shop-signboard",
    "in-sanchi": "agarwood-india-assam-sanchi-tree",
    "in-kerala": "agarwood-india-munnar-plant",
    "th-lanta": "agarwood-thailand-lanta-crassna",
    "th-chiangmai": "agarwood-thailand-chiangmai-tree",
    "leaves": "agarwood-leaf-closeup-veins",
    "tree-print": "agarwood-ancient-woodcut-illustration",
    "trunk-split": "agarwood-trunk-split-resin-band",
    "trunk-cut": "agarwood-trunk-cross-section-resin",
    "forest-visit": "agarwood-plantation-researcher-check",
    "woods-visit": "agarwood-plantation-guided-tour",
    "museum-tj": "agarwood-tianjin-museum-entrance",
    "museum-lot": "agarwood-museum-specimen-labels",
    "auction-lot": "agarwood-auction-preview-lot",
    "hk-shop": "agarwood-hongkong-sheungwan-shop",
    "middle-east": "agarwood-middleeast-incense-stall",
    "distill": "agarwood-oil-distillation-craft",
    "kodo-seat": "agarwood-kodo-seat-tools",
    "kodo-ritual": "agarwood-kodo-censer-tatami",
    "kodo-set": "agarwood-kodo-tool-set",
    "kodo-paper": "agarwood-kodo-folded-paper",
    "kodo-tray": "agarwood-kodo-incense-balls-tray",
    "kodo-scroll": "agarwood-kodo-painting-scroll",
    "maki-a": "agarwood-makie-incense-box",
    "maki-b": "agarwood-makie-box-pine-pattern",
    "maki-c": "agarwood-makie-box-full-set",
    "flame": "agarwood-direct-burning-flame",
    "chips-tray": "agarwood-chips-wooden-tray",
    "carving": "agarwood-carved-ornament",
    "thin-slice": "agarwood-pressed-slice-sheet",
    "thin-slice2": "agarwood-slice-resin-lines",
    "beads-mala": "agarwood-beads-mala-necklace",
    "beads-workshop": "agarwood-bead-workshop-1918",
    "incense-pot": "agarwood-incense-stick-holder",
    "incense-mud": "agarwood-excavated-incense-mud",
    "powder": "agarwood-powder-stall-closeup",
    "rope-incense": "agarwood-rope-incense-tibetan",
    "oil-bottle": "agarwood-essential-oil-bottle",
    "grade-board": "agarwood-grading-display-board",
    "museum-specimen": "agarwood-museum-wood-specimen",
    "kyara": "agarwood-kyara-highresin-closeup",
    "resin": "agarwood-infected-resin-crosssection",
    "sinensis": "agarwood-sinensis-whole-tree",
    "sinensis-plate": "agarwood-hongkong-sinensis-sign",
    "malaccensis": "agarwood-malaccensis-tree-leaves",
    "crassna": "agarwood-crassna-trunk-wound",
    "sapling": "agarwood-seedling-nursery",
    "fruits": "agarwood-tree-fruit-pod",
    "leaves-plate": "agarwood-leaf-specimen-plate",
    "soak": "agarwood-soak-water-test",
    "auction-hk": "agarwood-hongkong-auction-preview",
}

# ---- stock（11 個 jpg → webp）----
MAP1 = {
    "burn": "agarwood-burning-flame-test",
    "kyara": "agarwood-kyara-resin-macro",
    "oil": "agarwood-oil-extraction-closeup",
    "resin-infected": "agarwood-resin-infection-cut",
    "sapling": "agarwood-seedling-planting",
    "tree-crassna": "agarwood-crassna-tree-stand",
    "tree-fruits": "agarwood-fruits-on-tree",
    "tree-leaves": "agarwood-leaves-macro",
    "tree-malaccensis": "agarwood-malaccensis-tree-stand",
    "tree-sinensis": "agarwood-sinensis-tree-stand",
    "wood-specimen": "agarwood-wood-specimen-board",
}

# ---- 分類卡 ----
MAPCAT = {
    "overview": "category-agarwood-basics",
    "botany": "category-agarwood-tree-species",
    "formation": "category-agarwood-resin-formation",
    "origin": "category-agarwood-origin-regions",
    "quality": "category-agarwood-grade-quality",
    "form": "category-agarwood-product-forms",
    "way": "category-agarwood-incense-ceremony",
    "appraisal": "category-agarwood-appraisal-fake",
    "industry": "category-agarwood-market-trade",
    "law": "category-agarwood-cites-law",
    "culture": "category-agarwood-history-culture",
    "news": "category-agarwood-news-trend",
}

# ---- hero ----
MAPHERO = {
    "hero": "hero-agarwood-forest",
    "hero-full-20261220": "hero-agarwood-tree-full",
}

log = []

# 1) stock2 webp：直接改名
d2 = os.path.join(IMG, "stock2")
for old, new in MAP2.items():
    p_old, p_new = os.path.join(d2, old + ".webp"), os.path.join(d2, new + ".webp")
    if os.path.exists(p_old):
        if os.path.exists(p_new):
            os.remove(p_old)
            log.append(f"skip(已存在) {old}")
        else:
            os.replace(p_old, p_new)
            log.append(f"stock2 {old} -> {new}.webp")

# 2) stock jpg → webp
d1 = os.path.join(IMG, "stock")
for old, new in MAP1.items():
    src = os.path.join(d1, old + ".jpg")
    dst = os.path.join(d1, new + ".webp")
    if os.path.exists(src):
        im = Image.open(src).convert("RGB")
        im.save(dst, "WEBP", quality=86, method=6)
        os.remove(src)
        log.append(f"stock {old}.jpg -> {new}.webp ({os.path.getsize(dst)//1024}KB)")

# 3) 分類卡與 hero
for old, new in list(MAPCAT.items()):
    src, dst = os.path.join(IMG, f"cat_{old}.webp"), os.path.join(IMG, new + ".webp")
    if os.path.exists(src):
        os.replace(src, dst)
        log.append(f"cat cat_{old} -> {new}.webp")
for old, new in MAPHERO.items():
    src, dst = os.path.join(IMG, old + ".webp"), os.path.join(IMG, new + ".webp")
    if os.path.exists(src):
        os.replace(src, dst)
        log.append(f"hero {old} -> {new}.webp")

# 4) OG（維持 jpg，僅改 3seo 名）
for f in sorted(os.listdir(OG)):
    if not f.endswith(".jpg"):
        continue
    base = f[:-4]
    if base.startswith("og_cat_"):
        new = "og-agarwood-category-" + base[len("og_cat_"):]
    elif base.startswith("og_"):
        new = "og-agarwood-" + base[3:]
    else:
        continue
    os.replace(os.path.join(OG, f), os.path.join(OG, new + ".jpg"))
    log.append(f"og {f} -> {new}.jpg")

# 5) 更新 json
p = os.path.join(GEN, "stock2_credits.json")
cred2 = json.load(io.open(p, encoding="utf-8"))
for c in cred2:
    k = c["key"]
    if k in MAP2:
        c["key"] = MAP2[k]
        c["file"] = f"assets/img/stock2/{MAP2[k]}.webp"
json.dump(cred2, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

p = os.path.join(GEN, "stock_credits.json")
cred1 = json.load(io.open(p, encoding="utf-8"))
for c in cred1:
    base = c["file"].split("/")[-1].rsplit(".", 1)[0]
    if base in MAP1:
        c["file"] = f"/assets/img/stock/{MAP1[base]}.webp"
json.dump(cred1, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

p = os.path.join(GEN, "cat_credits.json")
credc = json.load(io.open(p, encoding="utf-8"))
for c in credc:
    s = c.get("slug")
    if s in MAPCAT:
        c["file"] = f"assets/img/{MAPCAT[s]}.webp"
json.dump(credc, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# 6) 更新 build.py
bp = os.path.join(GEN, "build.py")
src = io.open(bp, encoding="utf-8").read()

# 6a) cat_img 改為對照表
old_fn = '''def cat_img(c):
    return f"assets/img/cat_{c['slug']}.webp"'''
new_fn = '''CAT_IMG = {
    "overview": "category-agarwood-basics", "botany": "category-agarwood-tree-species",
    "formation": "category-agarwood-resin-formation", "origin": "category-agarwood-origin-regions",
    "quality": "category-agarwood-grade-quality", "form": "category-agarwood-product-forms",
    "way": "category-agarwood-incense-ceremony", "appraisal": "category-agarwood-appraisal-fake",
    "industry": "category-agarwood-market-trade", "law": "category-agarwood-cites-law",
    "culture": "category-agarwood-history-culture", "news": "category-agarwood-news-trend",
}

def cat_img(c):
    return "assets/img/%s.webp" % CAT_IMG.get(c["slug"], "category-agarwood-basics")'''
assert old_fn in src, "cat_img 區塊沒找到"
src = src.replace(old_fn, new_fn)

# 6b) _STOCK_BY_GROUP / _STOCK_BY_SLUG 內的舊 key 換新（只在這兩段內替換）
def patch_block(text, start_marker, end_marker, mapping):
    i = text.index(start_marker)
    j = text.index(end_marker, i) + len(end_marker)
    blk = text[i:j]
    for old, new in mapping.items():
        blk = blk.replace('"%s"' % old, '"%s"' % new)
    return text[:i] + blk + text[j:]

allmap = {}
allmap.update(MAP2)
allmap.update(MAP1)
src = patch_block(src, "_STOCK_BY_SLUG = {", "\n}\n", allmap)
src = patch_block(src, "_STOCK_BY_GROUP = {", "\n}\n", allmap)

# 6c) hero 與 og 路徑
src = src.replace("assets/img/hero.webp", "assets/img/hero-agarwood-forest.webp")
src = src.replace("assets/img/hero-full-20261220.webp", "assets/img/hero-agarwood-tree-full.webp")
src = src.replace('assets/og/og_cat_{cat[\'slug\']}.jpg', 'assets/og/og-agarwood-category-{cat[\'slug\']}.jpg')
src = src.replace('assets/og/og_cat_{c[\'slug\']}.jpg', 'assets/og/og-agarwood-category-{c[\'slug\']}.jpg')
for f, nf in [("og_home", "og-agarwood-home"), ("og_category", "og-agarwood-category"),
              ("og_articles", "og-agarwood-articles"), ("og_az", "og-agarwood-az-index"),
              ("og_tags", "og-agarwood-tags"), ("og_search", "og-agarwood-search"),
              ("og_favorites", "og-agarwood-favorites"), ("og_404", "og-agarwood-404"),
              ("og_admin", "og-agarwood-admin"), ("og_shop", "og-agarwood-shop")]:
    src = src.replace(f"assets/og/{f}.jpg", f"assets/og/{nf}.jpg")

io.open(bp, "w", encoding="utf-8").write(src)

print("\n".join(log))
print("總計處理", len(log), "筆")
