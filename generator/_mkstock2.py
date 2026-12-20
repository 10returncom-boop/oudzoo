# -*- coding: utf-8 -*-
"""建立 stock2 圖庫：依文章主題挑選的可商用照片（Wikimedia Commons）。
來源：_stock_pool2/pool3.json（新抓 58 張）、_stock_pool/pool.json（既有池）、assets/img/stock（既有 11 張）。
輸出：assets/img/stock2/<key>.webp（寬 1400）＋ generator/stock2_credits.json
"""
import io, json, os
from PIL import Image, ImageEnhance

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
P3 = json.load(io.open(os.path.join(ROOT, "_stock_pool2", "pool3.json"), encoding="utf-8"))
P1 = json.load(io.open(os.path.join(ROOT, "_stock_pool", "pool.json"), encoding="utf-8"))
OLD = {c["file"].split("/")[-1].rsplit(".", 1)[0]: c for c in
       json.load(io.open(os.path.join(ROOT, "generator", "stock_credits.json"), encoding="utf-8"))}
OUT = os.path.join(ROOT, "assets", "img", "stock2")
os.makedirs(OUT, exist_ok=True)

# key: (來源, 說明)；來源 = ("p3", i) / ("p1", i) / ("old", stock key)
PICKS = {
    # 產區與產地實景
    "vn-wood": (("p3", 0), "越南沉香的拍品木料，切口可見油脂分布。"),
    "vn-museum": (("p3", 4), "越南慶和省的沉香博物館外觀。"),
    "nhatrang-tower": (("p3", 5), "芽莊的沉香塔建築，當地以沉香為地方象徵。"),
    "vn-lot-a": (("p3", 2), "越南沉香木料的展品陳列。"),
    "vn-lot-b": (("p3", 3), "沉香木塊的斷面與油脂線。"),
    "id-forest": (("p3", 8), "印尼森林中尋香的情景，結香樹需逐棵檢視。"),
    "my-board-a": (("p3", 10), "馬來西亞的沉香樹解說牌（Matang Gaharu）。"),
    "my-board-b": (("p3", 11), "標示沉香樹種與編號的林地解說牌。"),
    "bn-sign": (("p3", 17), "汶萊植物園的 Aquilaria 解說牌。"),
    "id-stand": (("p3", 12), "展示台上的沉香木（Kayu Gaharu Andaman）。"),
    "my-box": (("p3", 14), "「馬來沉香」展示盒，盒內為切成小塊的香材。"),
    "my-shop": (("p3", 15), "標明 Kayu Gaharu 與學名的沉香店招牌。"),
    "in-sanchi": (("p1", 44), "印度阿薩姆的 Sanchi 樹（A. malaccensis）。"),
    "in-kerala": (("p1", 30), "印度慕納爾的 A. malaccensis 植株。"),
    "th-lanta": (("p1", 48), "泰國 Mu Ko Lanta 國家公園的 A. crassna。"),
    "th-chiangmai": (("p1", 46), "泰國清邁的 A. crassna 成樹。"),
    # 樹種與植物
    "leaves": (("p3", 43), "沉香樹葉片特寫，葉形與葉脈是辨識依據。"),
    "tree-print": (("p3", 36), "古籍中的沉香樹木刻圖，可見樹形與枝葉畫法。"),
    "trunk-split": (("p3", 35), "剖開的結香樹幹，白木與深色油脂交界清楚。"),
    "trunk-cut": (("p3", 13), "樹幹橫切面上的油脂聚集區。"),
    "forest-visit": (("p3", 41), "研究人員在造林地檢視沉香樹的生長狀況。"),
    "woods-visit": (("p3", 56), "造林地導覽，說明沉香樹的栽種與結香誘導。"),
    # 博物館、拍賣、市場
    "museum-tj": (("p3", 1), "天津沉香藝術博物館入口。"),
    "museum-lot": (("p3", 37), "博物館展出的沉香木塊與標本牌。"),
    "auction-lot": (("p3", 38), "拍賣預展的沉香木與編號標籤，估價前需逐件檢視。"),
    "hk-shop": (("p1", 14), "香港上環的香鋪街景，傳統香材零售現場。"),
    "middle-east": (("p1", 63), "中東市集的香料與薰香攤位。"),
    "distill": (("p3", 40), "沉香精油萃取的現場，工匠正舀取餾出的油液。"),
    # 香道與品香
    "kodo-seat": (("p3", 20), "香席上的香道具與香爐，蓆上品香的擺設。"),
    "kodo-ritual": (("p3", 19), "香爐置於榻榻米上，香道儀式中的基本配置。"),
    "kodo-set": (("p3", 23), "香道用具組：香盒、香爐、香箸與聽香紙。"),
    "kodo-paper": (("p3", 21), "香道用的摺紙與香具，講究次序與潔淨。"),
    "kodo-tray": (("p3", 22), "香盤上排列的香丸，聞香前先溫爐。"),
    "kodo-scroll": (("p3", 45), "日本香道古畫，描繪香盒、香爐與香具。"),
    "maki-a": (("p3", 44), "蒔繪香盒，日本香道收納香木的漆器。"),
    "maki-b": (("p3", 46), "蒔繪香盒側面，金粉松竹紋樣。"),
    "maki-c": (("p3", 47), "蒔繪香盒與香具的成套擺置。"),
    "flame": (("p3", 39), "沉香直接點燃的火焰與煙，明火品香的一種方式。"),
    "chips-tray": (("p3", 16), "木盤上的沉香木片，適合生聞與碎料使用。"),
    # 形式與加工
    "carving": (("p3", 42), "沉香雕件，順著油脂紋理雕刻而成。"),
    "thin-slice": (("p1", 10), "壓製成片的沉香薄片，可觀察油脂分布。"),
    "thin-slice2": (("p1", 11), "沉香切片近拍，油脂線呈深色條帶。"),
    "beads-mala": (("p1", 84), "菩提與香木念珠，手持唸誦的日常形式。"),
    "beads-workshop": (("p1", 86), "1914–1918 年日本製作念珠的作坊（公有領域）。"),
    "incense-pot": (("p1", 64), "線香插在香罐中的日常用法。"),
    "incense-mud": (("p1", 62), "出土的香泥塔，古代合香燃燒的遺留。"),
    "powder": (("p1", 71), "攤位上的香粉，顏色與細度反映原料。"),
    "rope-incense": (("p1", 81), "藏香繩，以香粉與黏合料搓製而成。"),
    "oil-bottle": (("p1", 2), "沉香精油，深色瓶身可避光保存。"),
    "grade-board": (("p3", 9), "沉香分級的展示板，依油脂、色澤與沉水程度排列。"),
    "museum-specimen": (("old", "wood-specimen"), "博物館展出的沉香木標本。"),
    "kyara": (("old", "kyara"), "高油脂沉香料特寫，黑色樹脂與褐色纖維交織。"),
    "resin": (("old", "resin-infected"), "感染結香後的橫切面，深色帶即油脂累積處。"),
    "sinensis": (("old", "tree-sinensis"), "A. sinensis（白木香）全株。"),
    "sinensis-plate": (("p1", 25), "香港公園裡的白木香解說牌與植株。"),
    "malaccensis": (("old", "tree-malaccensis"), "A. malaccensis 的樹形與葉片。"),
    "crassna": (("old", "tree-crassna"), "A. crassna 樹幹上的舊傷口，樹脂自傷處滲出凝固。"),
    "sapling": (("old", "sapling"), "沉香苗木，造林與復育的起點。"),
    "fruits": (("old", "tree-fruits"), "沉香樹的果實，成熟後開裂。"),
    "leaves-plate": (("old", "tree-leaves"), "沉香的葉片標本排列。"),
    "soak": (("p1", 45), "沉香碎料泡水的情景，為取油前的工序，也常被用來觀察沉水。"),
    "auction-hk": (("p1", 6), "香港拍賣預展上的沉香木，附編號與估價牌。"),
}

credits = []
for key, ((kind, ref), cap) in PICKS.items():
    if kind == "p3":
        c = P3[ref]
        src_path = c["local"]
        title, artist, lic, page = c["title"], c["artist"], c["lic"], c["page"]
    elif kind == "p1":
        c = P1[ref]
        src_path = c["local"]
        title, artist, lic, page = c["title"], c.get("artist", ""), c.get("lic", ""), c.get("page", "")
    else:
        c = OLD[ref]
        src_path = os.path.join(ROOT, c["file"].lstrip("/"))
        title, artist, lic, page = c["title"], c["artist"], c["license"], c["source"]
    im = Image.open(src_path).convert("RGB")
    w, h = im.size
    if w > 1400:
        im = im.resize((1400, round(h * 1400 / w)), Image.LANCZOS)
    out = os.path.join(OUT, key + ".webp")
    im.save(out, "WEBP", quality=84, method=6)
    if key in ("tw-soil", "trunk-split", "flame"):
        pass
    credits.append({"key": key, "file": "assets/img/stock2/%s.webp" % key, "caption": cap,
                    "title": title, "artist": artist, "license": lic, "source": page})

json.dump(credits, io.open(os.path.join(ROOT, "generator", "stock2_credits.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("built", len(credits), "images")
