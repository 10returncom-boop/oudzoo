# -*- coding: utf-8 -*-
"""修正第三輪指派：植物園那組其實是「花與花苞」照，改配樹種文章並改圖說；
木雕那組其實是「展櫃木料標本」，改圖說；木料主題 4 篇回退原圖，避免圖文不符。"""
import json, os

GEN = os.path.dirname(os.path.abspath(__file__))
p = os.path.join(GEN, "gen_credits.json")
cred = json.load(open(p, encoding="utf-8"))

# 1) 撤掉圖文不符的四篇（回退成原本的奇楠／博物館標本圖）
BAD = {"oil-judge", "qi-nan-overview", "why-precious", "black-qi-nan"}
cred = [c for c in cred if c.get("slug") not in BAD]

# 2) 植物園花照改配「樹種辨識」文章
FLOWER = {
    "agarwood-botanic-garden-wood-a": ("aquilaria-malaccensis", "馬六甲沉香（A. malaccensis）的花與花苞，為樹種辨識的關鍵特徵。（CC BY-SA 4.0，Wikimedia Commons）"),
    "agarwood-botanic-garden-wood-b": ("thymelaeaceae", "瑞香科植物的花：花萼筒狀、花瓣退化的典型構造。（CC BY-SA 4.0，Wikimedia Commons）"),
    "agarwood-botanic-garden-wood-c": ("aquilaria-genus", "沉香屬的花序與幼果，著生於葉腋。（CC BY-SA 4.0，Wikimedia Commons）"),
    "agarwood-botanic-garden-wood-d": ("agarwood-species", "沉香屬花朵近照，花被與雄蕊排列清楚。（CC BY-SA 4.0，Wikimedia Commons）"),
}
for c in cred:
    if c["key"] in FLOWER:
        c["slug"], c["caption"] = FLOWER[c["key"]]

# 3) 展櫃木料標本：圖說改為實況
DISPLAY = {
    "agarwood-carved-display-a": "展示櫃中的沉香木料，附編號標籤與檢測單。（CC BY-SA 4.0，Wikimedia Commons）",
    "agarwood-carved-display-b": "展售中的沉香木料，逐塊貼標記錄重量與等級。（CC BY-SA 4.0，Wikimedia Commons）",
    "agarwood-carved-display-c": "沉香木料標本近照，油脂線與外形不規則。（CC BY-SA 4.0，Wikimedia Commons）",
}
for c in cred:
    if c["key"] in DISPLAY:
        c["caption"] = DISPLAY[c["key"]]

json.dump(cred, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("credits", len(cred))
