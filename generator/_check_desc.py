# -*- coding: utf-8 -*-
import re, io, glob, os
root = r"D:\_____325WWW______21站\oudzoo.com\articles"
bad = 0
for f in sorted(glob.glob(os.path.join(root, "*.html"))):
    if f.endswith("index.html"):
        continue
    h = io.open(f, encoding="utf-8").read()
    d = re.findall(r'name="description" content="(.*?)"', h)
    if not d:
        print("NO DESC", f)
        continue
    d = d[0]
    ok = d[-1] in "。！？」"
    if len(d) < 70 or len(d) > 160 or not ok:
        bad += 1
        if bad <= 8:
            print(len(d), os.path.basename(f), "|", d[-30:])
print("異常", bad, "/", len(glob.glob(os.path.join(root, "*.html"))) - 1)
h = io.open(os.path.join(root, "royal-agarwood.html"), encoding="utf-8").read()
print(re.findall(r'name="description" content="(.*?)"', h)[0])
