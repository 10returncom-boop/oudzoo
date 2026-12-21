# -*- coding: utf-8 -*-
"""全面圖片檢查：掃全站 HTML/CSS 內所有圖片引用，逐一確認檔案存在；並找出沒有配圖的文章頁。"""
import io, os, re, json
from urllib.parse import unquote

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
SKIP = ("_deploy", "_存檔", "_shots", ".git", "generator", "_stock_pool", "_stock_pool2", ".wrangler",
        "___沉香知識百科_Agarwood-Encyclopedia", "_creative-design")
EXTS = (".webp", ".jpg", ".jpeg", ".png", ".gif", ".svg", ".avif")

pages, missing, nopig = [], [], []
attr_re = re.compile(r'(?:src|href|content|data-src)\s*=\s*["\']([^"\']+)["\']', re.I)
cssurl_re = re.compile(r'url\(\s*["\']?([^"\')]+)["\']?\s*\)', re.I)

def resolve(page_path, ref):
    ref = unquote(ref.split("#")[0].split("?")[0]).strip()
    if not ref or ref.startswith(("data:", "mailto:", "tel:", "javascript:")):
        return None
    if ref.startswith("http"):
        if "oudzoo.com/" not in ref:
            return None
        ref = ref.split("oudzoo.com/", 1)[1]
        return os.path.join(ROOT, ref.replace("/", os.sep))
    if ref.startswith("/"):
        return os.path.join(ROOT, ref.lstrip("/").replace("/", os.sep))
    return os.path.normpath(os.path.join(os.path.dirname(page_path), ref.replace("/", os.sep)))

# HTML
for dirpath, dirnames, filenames in os.walk(ROOT):
    if any(s in dirpath for s in SKIP):
        continue
    for fn in filenames:
        if not fn.endswith(".html"):
            continue
        p = os.path.join(dirpath, fn)
        pages.append(p)
        txt = io.open(p, encoding="utf-8", errors="ignore").read()
        refs = set(m.group(1) for m in attr_re.finditer(txt))
        refs |= set(m.group(1) for m in cssurl_re.finditer(txt))
        for r in refs:
            if not r.lower().split("?")[0].split("#")[0].endswith(EXTS):
                continue
            t = resolve(p, r)
            if t and not os.path.exists(t):
                missing.append((os.path.relpath(p, ROOT), r))
        # 文章頁是否至少有一張配圖（正文內的 <img>）
        if os.sep + "articles" + os.sep in p and fn != "index.html":
            if "<img" not in txt:
                nopig.append(fn)

# CSS
for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, "assets")):
    if any(s in dirpath for s in SKIP):
        continue
    for fn in filenames:
        if not fn.endswith(".css"):
            continue
        p = os.path.join(dirpath, fn)
        for m in cssurl_re.finditer(io.open(p, encoding="utf-8", errors="ignore").read()):
            r = m.group(1)
            if not r.lower().split("?")[0].endswith(EXTS):
                continue
            t = resolve(p, r)
            if t and not os.path.exists(t):
                missing.append((os.path.relpath(p, ROOT), r))

print(f"掃描頁面 {len(pages)} 頁")
print(f"缺圖引用 {len(missing)} 筆")
for a, b in sorted(set(missing))[:40]:
    print("  ", a, "->", b)
print(f"沒有配圖的文章頁：{len(nopig)}")
for x in sorted(nopig)[:20]:
    print("  ", x)
