# -*- coding: utf-8 -*-
"""授權標示合規檢查：每張圖是否具備 ①作者 ②授權名稱＋連到原始頁 ③來源站名。"""
import io, os, re, glob

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
ok = 0
bad = []
noattr = []
for f in sorted(glob.glob(os.path.join(ROOT, "articles", "*.html"))):
    if os.path.basename(f) == "index.html":
        continue
    h = io.open(f, encoding="utf-8").read()
    m = re.search(r'<figcaption>(.*?)</figcaption>', h, re.S)
    if not m:
        noattr.append(os.path.basename(f))
        continue
    cap = m.group(1)
    has_artist = "圖／" in cap and len(re.sub(r"<[^>]+>", "", cap)) > 8
    has_lic = bool(re.search(r"(CC0|CC BY|Public domain)", cap))
    has_link = ("commons.wikimedia.org" in cap) or ("inaturalist.org" in cap)
    if has_artist and has_lic and has_link:
        ok += 1
    else:
        bad.append((os.path.basename(f), has_artist, has_lic, has_link))
print("compliant:", ok, "non-compliant:", len(bad), "no-caption:", len(noattr))
for b in bad[:8]:
    print(b)
