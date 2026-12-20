# -*- coding: utf-8 -*-
import io, os, re, glob

ROOT = r"D:\_____325WWW______21站\oudzoo.com"
noimg, missing, ok = [], [], 0
usage = {}
for f in sorted(glob.glob(os.path.join(ROOT, "articles", "*.html"))):
    html = io.open(f, encoding="utf-8").read()
    m = re.search(r'<figure class="stock-fig"><img src="\.\./(assets/img/[^"]+)"', html)
    name = os.path.basename(f).replace(".html", "")
    if name == "index":
        continue
    if not m:
        noimg.append(name)
        continue
    src = m.group(1)
    if not os.path.exists(os.path.join(ROOT, src.replace("/", os.sep))):
        missing.append((name, src))
        continue
    ok += 1
    usage.setdefault(src, []).append(name)
print("ok:", ok, "no-img:", len(noimg), "missing:", len(missing))
print("no-img list:", noimg[:12])
print("missing:", missing[:6])
print("distinct images used:", len(usage))
top = sorted(usage.items(), key=lambda kv: -len(kv[1]))[:6]
for k, v in top:
    print(len(v), k, v[:4])
