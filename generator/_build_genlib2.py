# -*- coding: utf-8 -*-
"""第二輪：把剩餘被多篇共用的圖，換成主題相符的授權真圖（iNaturalist 現地植株／Commons 市場・文獻・香席）。"""
import json, os, re, time, io, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "assets", "img", "stock3")
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}
inat = json.load(open(os.path.join(ROOT, "generator", "_inat_candidates.json"), encoding="utf-8"))
cmn = json.load(open(os.path.join(ROOT, "generator", "_commons_candidates.json"), encoding="utf-8"))
cred = json.load(open(os.path.join(ROOT, "generator", "gen_credits.json"), encoding="utf-8"))
used = {c["key"] for c in cred} | {c["file"].split("/")[-1].rsplit(".", 1)[0] for c in
        json.load(open(os.path.join(ROOT, "generator", "stock2_credits.json"), encoding="utf-8"))}

PLAN = []
def I(slug, taxon, n, name, cap): PLAN.append((slug, "inat", (taxon, n), name, cap))
def C(slug, needles, name, cap): PLAN.append((slug, "cm", needles, name, cap))

C("agarwood-price", ("souk Riyadh",), "agarwood-incense-market-riyadh", "中東香料市場的香品攤位，乳香與沉香並列。（CC BY-SA 4.0，Wikimedia Commons）")
C("smell-identify", ("Incense stick pots",), "agarwood-incense-stick-jars", "攤位上整排線香罐，可逐一聞香。（CC BY-SA 4.0，Wikimedia Commons）")
C("agarwood-vs-sandalwood", ("shop Petra",), "agarwood-spice-shop-petra", "香料店內陳列的香木與香料，沉香與檀香常並售。（CC BY-SA 4.0，Wikimedia Commons）")
C("agarwood-literature", ("Legatio Batavica",), "agarwood-ancient-print-page", "十七世紀航海見聞錄中的香木記載頁。（PD，Wikimedia Commons）")
C("agarwood-name", ("Stadsbib",), "agarwood-old-book-page", "古籍中關於香木名稱與產地的記述。（PD，Wikimedia Commons）")
C("customs-seizures-2026", ("Incense import boxes",), "agarwood-incense-import-cartons", "香品進口紙箱與標籤，貿易與查驗的第一線。（CC BY-SA 4.0，Wikimedia Commons）")
C("oud-perfume", ("Alhusn-market",), "agarwood-oud-market-stall", "中東市場的沉香香水與香材攤位。（CC BY-SA 4.0，Wikimedia Commons）")
C("trade-contract", ("Nag Champa",), "agarwood-incense-brand-packs", "市售線香品牌包裝，成分與產地標示不一。（CC BY-SA 4.0，Wikimedia Commons）")
C("incense-seat", ("香道 (2)",), "agarwood-kodo-seat-cushion", "香席上的香具與坐席布置。（CC BY-SA 4.0，Wikimedia Commons）")
I("hainan-agarwood", "Aquilaria sinensis", 6, "agarwood-sinensis-hainan-stand", "土沉香林相，攝於華南。（CC0，iNaturalist）")
I("guangdong-cites-export-2026", "Aquilaria sinensis", 7, "agarwood-sinensis-guangdong-stand", "土沉香植株與林下環境。（CC0，iNaturalist）")
I("two-systems", "Aquilaria malaccensis", 2, "agarwood-malaccensis-malaysia-stand", "A. malaccensis 植株，攝於馬來西亞。（CC BY，iNaturalist）")
I("star-island-system", "Aquilaria malaccensis", 3, "agarwood-malaccensis-malaysia-canopy", "A. malaccensis 樹冠。（CC BY，iNaturalist）")
I("hui-an-system", "Aquilaria", 15, "agarwood-wild-tree-vietnam-type", "沉香屬野生植株，結香前的自然狀態。（CC BY，iNaturalist）")
I("kalimantan", "Aquilaria", 16, "agarwood-wild-tree-borneo-type", "沉香屬植株，婆羅洲類型。（CC BY，iNaturalist）")
I("fungal-induction-2026", "Aquilaria", 17, "agarwood-wild-tree-fungal-wound", "沉香屬樹幹的腐朽與菌害傷口。（CC BY，iNaturalist）")
I("resin-time", "Aquilaria", 18, "agarwood-wild-tree-old-wound", "沉香屬樹幹多年舊傷，木質已變色。（CC BY，iNaturalist）")
I("agarwood-not-wood", "Aquilaria", 19, "agarwood-wild-tree-wood-grain", "沉香屬木材紋理與邊材。（CC BY，iNaturalist）")
I("origin-fake", "Aquilaria", 20, "agarwood-wild-tree-natural-scar", "野生沉香屬植株的自然傷痕，真品結香的起點。（CC BY，iNaturalist）")
I("aquilaria-filaria", "Aquilaria", 21, "agarwood-filaria-leaf-detail", "沉香屬葉片細節，可用於比對葉形。（CC BY，iNaturalist）")
I("gyrinops-genus", "Gyrinops", 1, "agarwood-gyrinops-papua-foliage", "擬沉香屬（Gyrinops）枝葉，攝於印尼巴布亞。（CC BY，iNaturalist）")
I("gcms-origin-2026", "Aquilaria sinensis", 8, "agarwood-sinensis-research-tree", "供研究取樣的土沉香植株。（CC0，iNaturalist）")
I("fusen-red-soil", "Aquilaria", 22, "agarwood-wild-tree-red-soil", "沉香屬植株與紅壤林地。（CC BY，iNaturalist）")
I("resin-kinds", "Aquilaria", 23, "agarwood-wild-tree-resin-pocket", "沉香屬樹幹局部，可見深色油脂聚集。（CC BY，iNaturalist）")
I("agarwood-tea", "Aquilaria sinensis", 9, "agarwood-sinensis-leaf-tea-material", "土沉香葉片，為沉香茶的原料。（CC0，iNaturalist）")
I("tea-incense", "Aquilaria sinensis", 10, "agarwood-sinensis-leaf-shape", "土沉香葉形與葉脈。（CC0，iNaturalist）")
I("bead-material", "Aquilaria", 24, "agarwood-wild-tree-heartwood", "沉香屬木材心材部位。（CC BY，iNaturalist）")
I("grading-standards", "Aquilaria", 25, "agarwood-wild-tree-grade-sample", "沉香屬植株木材，作為分級比對樣本。（CC BY，iNaturalist）")

done, fail, skip = [], [], []
for slug, kind, key, name, cap in PLAN:
    if name in used:
        skip.append((slug, name)); continue
    out = os.path.join(DST, name + ".webp")
    if os.path.exists(out):
        continue
    if kind == "inat":
        r = next((x for x in inat if x["taxon"] == key[0]), None)
        rows = [x for x in inat if x["taxon"] == key[0]]
        r = rows[key[1]] if len(rows) > key[1] else None
        if r is None:
            fail.append((slug, "no inat")); continue
        url, lic, artist, page = r["url"], r["license"].upper(), r["artist"] or "iNaturalist 使用者", r["page"]
        title = f"iNaturalist photo {r['photo_id']}"
    else:
        r = next((x for x in cmn if all(nd.lower() in x["title"].lower() for nd in key)), None)
        if r is None:
            fail.append((slug, "no cm")); continue
        url = r["thumb"].replace("/1600px-", "/1280px-")
        lic, artist = r["license"], re.sub(r"<[^>]+>", "", r["artist"])[:80]
        page, title = r["page"], r["title"]
    try:
        raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(out, "WEBP", quality=82, method=6)
        cred.append({"key": name, "file": f"assets/img/stock3/{name}.webp", "caption": cap,
                     "title": title, "artist": artist, "license": lic, "source": page, "slug": slug})
        done.append(slug); print("OK", slug, "->", name)
    except Exception as ex:
        fail.append((slug, str(ex)[:60]))
    time.sleep(1.1)

json.dump(cred, open(os.path.join(ROOT, "generator", "gen_credits.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("新增", len(done), "跳過同名", len(skip), "失敗", len(fail))
for s, e in fail: print("  FAIL", s, e)
