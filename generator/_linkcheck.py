# -*- coding: utf-8 -*-
"""線上站台檢查：404 連結 + 破圖（HEAD 檢查所有頁面與圖片）。"""
import re, io, ssl, sys, time
import urllib.request, urllib.parse, urllib.error
from concurrent.futures import ThreadPoolExecutor

BASE = "https://oudzoo.com"
CTX = ssl.create_default_context()
UA = {"User-Agent": "Mozilla/5.0 (compatible; oudzoo-linkcheck/1.0)"}
seen_pages, seen_assets = set(), set()
bad_pages, bad_assets = [], []

def fetch(url, method="GET", timeout=25):
    req = urllib.request.Request(url, headers=UA, method=method)
    with urllib.request.urlopen(req, timeout=timeout, context=CTX) as r:
        return r.status, r.read() if method == "GET" else b""

def norm(href, page):
    href = href.strip().split("#")[0]
    if not href or href.startswith(("mailto:", "tel:", "javascript:", "data:")):
        return None
    u = urllib.parse.urljoin(page, href)
    if not u.startswith(BASE):
        return None
    sp = urllib.parse.urlsplit(u)
    q = urllib.parse.quote(sp.query, safe="=&%")
    path = urllib.parse.quote(urllib.parse.unquote(sp.path), safe="/%")
    return urllib.parse.urlunsplit((sp.scheme, sp.netloc, path, q, ""))

def check_page(url):
    try:
        st, body = fetch(url)
        if st != 200:
            bad_pages.append((st, url))
            return
        html = body.decode("utf-8", "ignore")
        for m in re.finditer(r'(?:href|src)="([^"]+)"', html):
            u = norm(m.group(1), url)
            if not u:
                continue
            if re.search(r'\.(jpg|jpeg|png|webp|svg|gif|css|js|ico|xml|json)$', u, re.I):
                seen_assets.add(u)
            else:
                seen_pages.add(u)
    except urllib.error.HTTPError as e:
        bad_pages.append((e.code, url))
    except Exception as e:
        bad_pages.append((str(e)[:40], url))

def check_asset(url):
    try:
        st, _ = fetch(url, "HEAD")
        if st != 200:
            bad_assets.append((st, url))
    except urllib.error.HTTPError as e:
        bad_assets.append((e.code, url))
    except Exception as e:
        bad_assets.append((str(e)[:40], url))

# 1) sitemap
try:
    st, b = fetch(BASE + "/sitemap.xml")
    sm = re.findall(r"<loc>([^<]+)</loc>", b.decode("utf-8", "ignore"))
    for u in sm:
        seen_pages.add(u.strip())
except Exception as e:
    print("sitemap err", e)

# 2) 首頁與主要入口
for p in ("/", "/blog/", "/az.html", "/search.html", "/favorites.html", "/tags/index.html", "/shop/"):
    seen_pages.add(BASE + p)

# 3) 逐層抓（最多 3 輪）
for depth in range(3):
    todo = [u for u in list(seen_pages) if u not in getattr(check_page, "_done", set())]
    if not todo:
        break
    if not hasattr(check_page, "_done"):
        check_page._done = set()
    with ThreadPoolExecutor(max_workers=12) as ex:
        list(ex.map(check_page, todo))
    check_page._done.update(todo)
    print("round", depth + 1, "pages", len(check_page._done), "assets", len(seen_assets))

with ThreadPoolExecutor(max_workers=16) as ex:
    list(ex.map(check_asset, sorted(seen_assets)))

print("=== 檢查結果 ===")
print("頁面數", len(check_page._done), "資源數", len(seen_assets))
print("404/錯誤頁面", len(bad_pages))
for st, u in bad_pages[:60]:
    print("  PAGE", st, u)
print("破圖/錯誤資源", len(bad_assets))
for st, u in bad_assets[:60]:
    print("  ASSET", st, u)
