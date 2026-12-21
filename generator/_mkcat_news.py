# -*- coding: utf-8 -*-
"""新增分類卡 cat_news.webp：取 stock2/auction-hk.webp（香港拍賣預展），並寫入 cat_credits.json"""
import io, json, os
from PIL import Image

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
SRC = os.path.join(ROOT, "assets", "img", "stock2", "auction-hk.webp")
OUT = os.path.join(ROOT, "assets", "img", "cat_news.webp")

sc = {c["key"]: c for c in json.load(io.open(os.path.join(ROOT, "generator", "stock2_credits.json"), encoding="utf-8"))}["auction-hk"]

im = Image.open(SRC).convert("RGB")
w, h = im.size
# 取上方 16:10 區塊，裁成卡片比例
th = int(w * 10 / 16)
if th < h:
    im = im.crop((0, 0, w, th))
if im.size[0] > 900:
    im = im.resize((900, round(im.size[1] * 900 / im.size[0])), Image.LANCZOS)
im.save(OUT, "WEBP", quality=86, method=6)
print("wrote", OUT, im.size)

p = os.path.join(ROOT, "generator", "cat_credits.json")
cred = json.load(io.open(p, encoding="utf-8"))
cred = [c for c in cred if c.get("slug") != "news"]
cred.append({
    "slug": "news", "file": "assets/img/cat_news.webp",
    "caption": "拍賣預展上的沉香木與編號估價牌——2026 年的行情消息多半從這裡傳出來。",
    "title": sc["title"], "artist": sc["artist"], "license": sc["license"],
    "source": sc["source"], "modified": True,
})
json.dump(cred, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("cat_credits", len(cred))
