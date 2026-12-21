# -*- coding: utf-8 -*-
"""掃最終 HTML 的 h1/h2，檢查禁用詞與空標題。"""
import glob, re, os, collections

root = r"D:\_____325WWW______21站\oudzoo.com"
BAN = ["小結", "概述", "實務問答", "常見問題", "結語", "總結", "延伸閱讀", "導讀",
       "完整解析", "總整理", "一次搞懂", "完整指南", "完整比較", "完整解說", "完整說明",
       "重點整理", "懶人包", "全面解析", "深度解析", "重點解析"]

hit = []
empty = []
cnt = 0
h1s = []
for f in sorted(glob.glob(os.path.join(root, "articles", "*.html"))):
    html = open(f, encoding="utf-8").read()
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    if m:
        h1s.append((os.path.basename(f), re.sub(r"<[^>]+>", "", m.group(1)).strip()))
    for h in re.findall(r"<h2[^>]*>(.*?)</h2>", html, re.S):
        t = re.sub(r"<[^>]+>", "", h).strip()
        cnt += 1
        if not t:
            empty.append(os.path.basename(f))
        for b in BAN:
            if b in t:
                hit.append((os.path.basename(f), t))
                break

print("文章數", len(h1s), "H2 數", cnt)
print("空 H2", len(empty))
print("禁用詞命中", len(hit))
for h in hit[:20]:
    print("  ", h)
print("--- 抽樣 H1 ---")
for n, t in h1s[:3] + h1s[125:129] + h1s[-3:]:
    print(n, "::", t)
