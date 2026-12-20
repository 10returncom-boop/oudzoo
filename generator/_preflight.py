# -*- coding: utf-8 -*-
"""上線前檢查：內部連結、資源、SEO、結構、內容狀態。輸出 _preflight_report.txt"""
import os, re, json, collections
from urllib.parse import urlparse, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = "https://oudzoo.com"
HTML_ATTR = re.compile(r'(?:href|src)\s*=\s*"([^"]+)"', re.I)
CSS_URL = re.compile(r'url\(([^)]+)\)', re.I)

pages = []
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if not d.startswith("_") and d not in ("generator", "node_modules", ".git")]
    for fn in filenames:
        if fn.endswith(".html"):
            pages.append(os.path.join(dirpath, fn))
pages.sort()

broken, missing_assets, anchors_bad = [], [], []
ext_links = collections.Counter()
titles, descs, h1s = {}, {}, {}
noalt, lang_bad, canon_bad, og_missing = [], [], [], []
internal_set = {os.path.relpath(p, ROOT).replace(os.sep, "/") for p in pages}
internal_set |= {"", "index.html"}

for p in pages:
    rel = os.path.relpath(p, ROOT).replace(os.sep, "/")
    src = open(p, encoding="utf-8").read()
    base = os.path.dirname(p)
    for attr in HTML_ATTR.findall(src):
        a = attr.strip()
        if a.startswith(("http://", "https://", "//", "mailto:", "tel:", "javascript:", "#", "data:")):
            if a.startswith(("http://", "https://")):
                ext_links[urlparse(a).netloc] += 1
            continue
        target = a.split("#")[0].split("?")[0]
        if not target or " " in target or "+" in target or "'" in target:
            continue  # 略過 JS 字串拼接造成的假連結
        if target.startswith("/"):
            full = os.path.normpath(os.path.join(ROOT, unquote(target).lstrip("/")))
        else:
            full = os.path.normpath(os.path.join(base, unquote(target)))
        if not os.path.exists(full) and not os.path.exists(full + ".html"):
            (missing_assets if target.startswith("assets/") or "/assets/" in target else broken).append((rel, a))
    # CSS 內的 url()
    if rel.endswith(".html"):
        m = re.search(r"<title>(.*?)</title>", src, re.S)
        if m:
            titles.setdefault(m.group(1).strip(), []).append(rel)
        m = re.search(r'name="description"\s+content="(.*?)"', src, re.S)
        if m:
            descs[rel] = len(m.group(1))
        h1s[rel] = len(re.findall(r"<h1[ >]", src))
        if 'lang="zh-Hant' not in src:
            lang_bad.append(rel)
        if f'rel="canonical" href="{SITE_URL}' not in src and SITE_URL not in src:
            canon_bad.append(rel)
        if 'property="og:image"' not in src:
            og_missing.append(rel)
        for img in re.findall(r"<img\b[^>]*>", src):
            if "alt=" not in img:
                noalt.append((rel, img[:60]))

# CSS 資源
css_broken = []
for dirpath, dirnames, filenames in os.walk(os.path.join(ROOT, "assets")):
    for fn in filenames:
        if fn.endswith(".css"):
            cp = os.path.join(dirpath, fn)
            txt = open(cp, encoding="utf-8").read()
            for u in CSS_URL.findall(txt):
                u = u.strip().strip("'\"")
                if u.startswith(("data:", "http")):
                    continue
                fp = os.path.normpath(os.path.join(os.path.dirname(cp), u.split("?")[0]))
                if not os.path.exists(fp):
                    css_broken.append((os.path.relpath(cp, ROOT), u))

# 內容狀態
import sys
sys.path.insert(0, os.path.join(ROOT, "generator"))
import content_data as C

# ---- 大小寫敏感檢查（Windows 不敏感、Cloudflare/Linux 敏感）----
real_files = {}
for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules", "_存檔", "_shots")]
    for fn in filenames:
        full = os.path.join(dirpath, fn)
        relp = os.path.relpath(full, ROOT).replace(os.sep, "/")
        real_files[relp.lower()] = relp
case_bad = []
for p in pages:
    src = open(p, encoding="utf-8").read()
    for attr in HTML_ATTR.findall(src):
        a = attr.strip()
        if a.startswith(("http", "//", "mailto:", "tel:", "javascript:", "#", "data:")) or " " in a or "+" in a or "'" in a:
            continue
        t = unquote(a.split("#")[0].split("?")[0])
        if not t:
            continue
        full = os.path.normpath(os.path.join(ROOT, t.lstrip("/"))) if t.startswith("/") else os.path.normpath(os.path.join(os.path.dirname(p), t))
        relp = os.path.relpath(full, ROOT).replace(os.sep, "/")
        if relp in real_files.values():
            continue
        if relp.lower() in real_files:
            case_bad.append((os.path.relpath(p, ROOT).replace(os.sep, "/"), a, real_files[relp.lower()]))

# ---- 孤島頁（沒有任何頁面連到）----
linked = set()
for p in pages:
    src = open(p, encoding="utf-8").read()
    for attr in HTML_ATTR.findall(src):
        a = attr.strip()
        if a.startswith(("http", "//", "mailto:", "tel:", "#", "data:")) or " " in a or "+" in a or "'" in a:
            continue
        t = unquote(a.split("#")[0].split("?")[0])
        if not t:
            continue
        full = os.path.normpath(os.path.join(ROOT, t.lstrip("/"))) if t.startswith("/") else os.path.normpath(os.path.join(os.path.dirname(p), t))
        if os.path.isdir(full):
            full = os.path.join(full, "index.html")
        linked.add(os.path.relpath(full, ROOT).replace(os.sep, "/"))
orphans = [os.path.relpath(p, ROOT).replace(os.sep, "/") for p in pages
           if os.path.relpath(p, ROOT).replace(os.sep, "/") not in linked]

wip = [a["slug"] for a in C.A if a.get("wip")]
no_secs = [a["slug"] for a in C.A if not a.get("secs")]
short = []
for a in C.A:
    if a.get("secs"):
        n = len(re.sub(r"\s", "", "".join([a.get("s", "")] + [p for s in a["secs"] for p in s.get("paras", [])])))
        if n < 1500:
            short.append((a["slug"], n))
short.sort(key=lambda x: x[1])

sitemap = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
sm_urls = re.findall(r"<loc>(.*?)</loc>", sitemap)

report = []
w = report.append
w("=" * 64)
w("Oudzoo 上線前檢查報告")
w("=" * 64)
w(f"頁面總數：{len(pages)}（含 404 / 首頁 / 分類 / 條目 / BLOG）")
w(f"sitemap URL：{len(sm_urls)}")
w("")
w(f"[1] 損壞的內部連結：{len(broken)}")
for rel, a in broken[:40]:
    w(f"    {rel} -> {a}")
w(f"[2] 缺漏的資源檔：{len(missing_assets)}")
for rel, a in missing_assets[:40]:
    w(f"    {rel} -> {a}")
w(f"[3] CSS 內壞掉的 url()：{len(css_broken)}")
for rel, a in css_broken[:20]:
    w(f"    {rel} -> {a}")
w(f"[4] 圖片缺 alt：{len(noalt)}")
for rel, img in noalt[:20]:
    w(f"    {rel} :: {img}")
w(f"[5] 缺 canonical／站台網址：{len(canon_bad)}")
w(f"[6] 缺 og:image：{len(og_missing)}")
w(f"[7] lang 非 zh-Hant：{len(lang_bad)} " + "、".join(lang_bad))
w(f"[8] 標題重複：{sum(1 for t, ps in titles.items() if len(ps) > 1)} 組")
for t, ps in titles.items():
    if len(ps) > 1:
        w(f"    「{t}」× {len(ps)}：{ps[:3]}")
w(f"[9] H1 數量異常（≠1）：{sum(1 for k, v in h1s.items() if v != 1)}")
for k, v in h1s.items():
    if v != 1:
        w(f"    {k} h1={v}")
w(f"[10] 描述長度：最短 {min(descs.values()) if descs else 0} / 最長 {max(descs.values()) if descs else 0}")
w("")
w(f"[11] 外部網域：" + "、".join(f"{k}({v})" for k, v in ext_links.most_common(10)))
w(f"[13] 大小寫不符（部署後會 404）：{len(case_bad)}")
for rel, a, real in case_bad[:20]:
    w(f"    {rel} -> {a}（實際：{real}）")
w(f"[14] 孤島頁（無入口）：{len(orphans)} " + "、".join(orphans[:12]))
w(f"[15] 短描述（<70字元）：" + "、".join(f"{k}({v})" for k, v in descs.items() if v < 70)[:300])
w("")
w(f"[12] 內容狀態：條目 {len(C.A)} 篇 / 建置中 {len(wip)} / 無章節 {len(no_secs)} / 未達1500字 {len(short)}")
w("    未達 1500 字前 20 名：" + "、".join(f"{s}({n})" for s, n in short[:20]))
out = "\n".join(report)
open(os.path.join(ROOT, "_preflight_report.txt"), "w", encoding="utf-8").write(out)
print(out)
