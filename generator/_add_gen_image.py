# -*- coding: utf-8 -*-
"""下載生成圖 → 轉 1600 寬 WebP → 存入 assets/img/stock2（3seo 檔名）。含 3 次重試。"""
import os, json, time, urllib.request, io
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DST = os.path.join(ROOT, "assets", "img", "stock2")
os.makedirs(DST, exist_ok=True)

items = json.load(open(os.path.join(ROOT, "generator", "_gen_in.json"), encoding="utf-8"))
ok, fail = [], []
for it in items:
    url, name = it["url"], it["name"]
    out = os.path.join(DST, name + ".webp")
    if os.path.exists(out) and os.path.getsize(out) > 20000:
        print("SKIP", name)
        continue
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            raw = urllib.request.urlopen(req, timeout=90).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            if im.width > 1600:
                im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
            im.save(out, "WEBP", quality=82, method=6)
            ok.append((name, os.path.getsize(out)))
            break
        except Exception as ex:
            if attempt == 2:
                fail.append((name, str(ex)))
            else:
                time.sleep(2)

for n, s in ok:
    print(f"OK {n}.webp {s//1024} KB")
for n, e in fail:
    print("FAIL", n, e)
print("完成", len(ok), "/", len(items))
