# -*- coding: utf-8 -*-
"""建立「授權真圖」新圖庫：iNaturalist（CC）＋ Wikimedia Commons（CC），
下載 → 1600 寬 WebP → 3seo 命名 → 寫入 gen_credits.json。只下載指派表中用到的圖。"""
import json, os, re, time, io, urllib.request
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "assets", "img", "stock3")
os.makedirs(DST, exist_ok=True)
UA = {"User-Agent": "OudzooBot/1.0 (educational agarwood encyclopedia)"}

inat = json.load(open(os.path.join(ROOT, "generator", "_inat_candidates.json"), encoding="utf-8"))
cmn = json.load(open(os.path.join(ROOT, "generator", "_commons_candidates.json"), encoding="utf-8"))


def inat_pick(taxon, n):
    rows = [r for r in inat if r["taxon"] == taxon]
    return rows[n]


def cm_pick(*needles):
    for r in cmn:
        t = r["title"].replace("File:", "")
        if all(nd.lower() in t.lower() for nd in needles):
            return r
    return None


# ---------- 指派表：(slug, 來源, 新檔名, 圖說) ----------
PLAN = []


def I(slug, taxon, n, name, cap):
    PLAN.append((slug, "inat", (taxon, n), name, cap))


def C(slug, needles, name, cap):
    PLAN.append((slug, "cm", needles, name, cap))


I("daraq-agarwood", "Aquilaria", 0, "agarwood-wild-tree-hongkong", "野生沉香屬植株，攝於香港柴灣。（CC BY，iNaturalist）")
I("manilau", "Aquilaria", 1, "agarwood-wild-tree-frasershill", "沉香屬植株與葉，攝於馬來西亞弗雷澤山。（CC BY，iNaturalist）")
I("cambodia-agarwood", "Aquilaria", 2, "agarwood-wild-tree-canopy", "沉香屬植株樹冠，攝於馬來西亞弗雷澤山。（CC BY，iNaturalist）")
I("laos-agarwood", "Aquilaria", 3, "agarwood-wild-tree-trunk", "沉香屬植株主幹與樹皮裂紋。（CC BY，iNaturalist）")
I("agarwood-cultivation", "Aquilaria sinensis", 0, "agarwood-sinensis-young-tree", "土沉香幼株，攝於高雄。（CC0，iNaturalist）")
I("ilian-papua", "Gyrinops", 0, "agarwood-gyrinops-papua-tree", "擬沉香屬（Gyrinops）植株，攝於印尼巴布亞。（CC BY，iNaturalist）")
I("sustainable", "Aquilaria sinensis", 1, "agarwood-sinensis-plantation-tree", "土沉香造林植株，攝於高雄。（CC0，iNaturalist）")
I("hainan-plantation-2026", "Aquilaria sinensis", 2, "agarwood-sinensis-leaves-branch", "土沉香的枝葉，攝於高雄。（CC0，iNaturalist）")
I("aceh", "Aquilaria", 4, "agarwood-wild-tree-leaves-dark", "沉香屬植株葉片，林下光線。（CC BY，iNaturalist）")
I("aquilaria-hirta", "Aquilaria", 5, "agarwood-wild-tree-foliage", "沉香屬枝葉特寫。（CC BY，iNaturalist）")
I("yunnan-agarwood", "Aquilaria sinensis", 3, "agarwood-sinensis-bark-macro", "土沉香樹皮紋理。（CC0，iNaturalist）")
I("myanmar-agarwood", "Aquilaria malaccensis", 0, "agarwood-malaccensis-assam-tree", "A. malaccensis 植株，攝於印度阿薩姆。（CC BY，iNaturalist）")
I("india-agarwood-2026", "Aquilaria malaccensis", 1, "agarwood-malaccensis-assam-foliage", "A. malaccensis 枝葉，攝於印度阿薩姆。（CC BY，iNaturalist）")
I("philippines-agarwood-2026", "Aquilaria", 6, "agarwood-wild-tree-saplings", "沉香屬小苗與母株。（CC BY，iNaturalist）")
I("aquilaria-beccariana", "Aquilaria", 7, "agarwood-wild-tree-underside", "沉香屬葉背與葉脈。（CC BY，iNaturalist）")
I("endangered-tree", "Aquilaria sinensis", 4, "agarwood-sinensis-wild-stand", "土沉香野生植株，攝於高雄。（CC0，iNaturalist）")
I("fallen-tree", "Aquilaria", 8, "agarwood-wild-tree-buttress", "沉香屬植株根部與板根。（CC BY，iNaturalist）")
I("live-resin", "Aquilaria", 9, "agarwood-wild-tree-scar", "沉香屬樹幹上的舊傷痕。（CC BY，iNaturalist）")
I("insect-hole", "Aquilaria", 10, "agarwood-wild-tree-hollow", "沉香屬樹幹孔洞與腐朽處。（CC BY，iNaturalist）")
I("soil-sink", "Aquilaria", 11, "agarwood-wild-tree-dark-wood", "沉香屬樹幹深色部位。（CC BY，iNaturalist）")
I("sand-sink", "Aquilaria", 12, "agarwood-wild-tree-base", "沉香屬植株基部與土壤。（CC BY，iNaturalist）")
I("taiwan-agarwood", "Aquilaria sinensis", 5, "agarwood-sinensis-taiwan-grove", "土沉香林，攝於台灣。（CC0，iNaturalist）")

C("agarwood-tcm", ("Tung Street",), "agarwood-herb-shop-jars", "香港上環東街藥材店裡的沉香，玻璃罐分裝陳列。（CC BY-SA 4.0，Wikimedia Commons）")
C("curing", ("Natural", "incense materials kept"), "agarwood-material-storage-bags", "香材分裝保存，布袋與容器標示產地與批次。（CC BY-SA 4.0，Wikimedia Commons）")
C("agarwood-pillow", ("Koo equipment",), "agarwood-kodo-tools-tray", "香道用具：香爐、香盒與銀葉，整套置於托盤。（PD，Wikimedia Commons）")
C("incense-health", ("Set for the incense game",), "agarwood-incense-game-set", "香道「源氏香」用具與香包。（CC0，Wikimedia Commons）")
C("certificate", ("Shenzhen Museum",), "agarwood-museum-specimen-label", "博物館展出的沉香標本與說明牌。（CC BY-SA 4.0，Wikimedia Commons）")
C("green-qi-nan", ("SZ Shenzhen Museum",), "agarwood-museum-exhibit-wood", "博物館陳列的沉香木，油脂分布清晰。（CC BY-SA 4.0，Wikimedia Commons）")
C("how-to-identify", ("香道具",), "agarwood-kodo-gu-tool-set", "日本香道具組：香爐、香筷與香盤。（CC BY-SA 4.0，Wikimedia Commons）")
C("science-sinking-density-2026", ("soaking small pieces",), "agarwood-water-soaking-oil", "沉香碎料浸水，準備蒸餾取油。（CC BY-SA 4.0，Wikimedia Commons）")
C("beginner-guide", ("XinHui",), "agarwood-incense-factory-drying", "製香廠的曬香場，成排香品日曬。（CC BY-SA 3.0，Wikimedia Commons）")
C("export-rule", ("Macau", "handic"), "agarwood-incense-workshop-macau", "澳門傳統製香作坊。（CC BY-SA 4.0，Wikimedia Commons）")
C("storage", ("唐招提寺",), "agarwood-kodo-ceremony-hall", "日本唐招提寺的香會場景。（CC BY-SA 4.0，Wikimedia Commons）")
C("collection-investment", ("Natural", "incense materials"), "agarwood-raw-materials-spread", "各種天然香材原料平鋪展示。（CC BY-SA 4.0，Wikimedia Commons）")
C("pressed-oil", ("Agar Oil",), "agarwood-oil-bottle", "沉香油成品。（CC BY-SA 4.0，Wikimedia Commons）")
C("look-grain", ("Kayu Gaharu",), "agarwood-kayu-gaharu-chips", "沉香木（Kayu Gaharu）碎料。（CC BY-SA 4.0，Wikimedia Commons）")
C("oil-line", ("Highend Agarwood Kyara",), "agarwood-highend-kyara-wood", "高等級奇楠木，油脂線密布。（CC0，Wikimedia Commons）")
C("fake-agarwood", ("Infected Agarwood",), "agarwood-infected-wood-malaysia", "馬來西亞感染結香的沉香木。（CC0，Wikimedia Commons）")
C("incense-seal", ("香篆",), "agarwood-incense-seal-mould", "香篆：把香粉壓印成圖案後點燃。（CC BY-SA 4.0，Wikimedia Commons）")
C("home-incense", ("Burning Incense",), "agarwood-incense-stick-smoke", "線香燃燒的煙。（CC BY-SA 4.0，Wikimedia Commons）")
C("indirect-heating", ("Burning Incense a",), "agarwood-incense-heat-smoke", "香品受熱後升起的煙。（CC BY-SA 4.0，Wikimedia Commons）")
C("agarwood-zen", ("京山調香道場",), "agarwood-kodo-dojo-hall", "日本香道場的香席空間。（CC BY-SA 4.0，Wikimedia Commons）")
C("song-incense", ("Chinese prayer items",), "agarwood-incense-shop-shelves", "香舖貨架上的各式香品。（CC BY-SA 3.0，Wikimedia Commons）")
C("incense-civilization", ("中山",), "agarwood-incense-factory-guangdong", "廣東中山的製香廠。（CC0，Wikimedia Commons）")
C("modern-use", ("Burning incense",), "agarwood-incense-burning-close", "香品燃燒的近照。（CC BY-SA 4.0，Wikimedia Commons）")
C("smell-raw", ("Natural incense powder",), "agarwood-incense-powder-pile", "香粉堆置待用。（CC BY-SA 4.0，Wikimedia Commons）")

print("指派筆數:", len(PLAN))
credits, done, fail = [], [], []
for slug, kind, key, name, cap in PLAN:
    out = os.path.join(DST, name + ".webp")
    if os.path.exists(out):
        continue
    if kind == "inat":
        r = inat_pick(*key)
        if r is None:
            fail.append((slug, "no inat")); continue
        url = r["url"]
        lic = r["license"].upper()
        artist = r["artist"] or "iNaturalist 使用者"
        page = r["page"]
        title = f"iNaturalist photo {r['photo_id']}"
    else:
        r = cm_pick(*key)
        if r is None:
            fail.append((slug, "no cm " + str(key))); continue
        url = r["thumb"].replace("/1600px-", "/1280px-")
        lic = r["license"]
        artist = re.sub(r"<[^>]+>", "", r["artist"])[:80]
        page = r["page"]
        title = r["title"]
    try:
        req = urllib.request.Request(url, headers=UA)
        raw = urllib.request.urlopen(req, timeout=90).read()
        im = Image.open(io.BytesIO(raw)).convert("RGB")
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(out, "WEBP", quality=82, method=6)
        credits.append({"key": name, "file": f"assets/img/stock3/{name}.webp",
                        "caption": cap, "title": title, "artist": artist,
                        "license": lic, "source": page, "slug": slug})
        done.append((slug, name))
        print(f"OK {slug:34s} → {name}")
    except Exception as ex:
        fail.append((slug, str(ex)[:70]))
    time.sleep(1.2)

json.dump(credits, open(os.path.join(ROOT, "generator", "gen_credits.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("下載完成:", len(done), "失敗:", len(fail))
for s, e in fail:
    print("  FAIL", s, e)
