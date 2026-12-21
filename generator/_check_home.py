# -*- coding: utf-8 -*-
import re, io
h = io.open(r"D:\_____325WWW______21站\oudzoo.com\index.html", encoding="utf-8").read()
titles = re.findall(r'<div class="c-title">(.*?)</div>', h)
print("首頁卡片標題數", len(titles))
for t in titles:
    print("  ", re.sub(r"<[^>]+>", "", t)[:60])
cats = re.findall(r'<div class="c-kicker">分類 CH\.(\d+)</div>\s*<div class="c-title">(.*?)</div>', h)
print("分類卡", len(cats), [c[1] for c in cats])
