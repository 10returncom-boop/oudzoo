# -*- coding: utf-8 -*-
"""shop/products 的 6 張 JPG → WebP + 3seo 檔名，並更新 shop/index.html 引用。"""
import io, os
from PIL import Image

SHOP = r"D:\_____325WWW______21站\oudzoo.com\shop"
P = os.path.join(SHOP, "products")

MAP = {
    "electronic-burner": "shop-agarwood-electronic-burner",
    "grade-guide": "shop-agarwood-grade-guide",
    "huian-incense": "shop-agarwood-huian-incense",
    "oudzoo-incense-banner": "shop-agarwood-incense-banner",
    "oudzoo-tool-banner": "shop-agarwood-tool-banner",
    "wood-sample-set": "shop-agarwood-wood-sample-set",
}

html_p = os.path.join(SHOP, "index.html")
html = io.open(html_p, encoding="utf-8").read()

for old, new in MAP.items():
    src = os.path.join(P, old + ".jpg")
    dst = os.path.join(P, new + ".webp")
    if os.path.exists(src):
        im = Image.open(src).convert("RGB")
        im.save(dst, "WEBP", quality=86, method=6)
        os.remove(src)
        print(f"{old}.jpg -> {new}.webp  {im.size}  {os.path.getsize(dst)//1024}KB")
    html = html.replace(f"products/{old}.jpg", f"products/{new}.webp")

io.open(html_p, "w", encoding="utf-8").write(html)
print("剩餘 jpg 引用：", html.count(".jpg"))
