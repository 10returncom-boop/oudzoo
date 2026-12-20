# -*- coding: utf-8 -*-
"""清理 credits 的 artist 欄：去 HTML 連結、entity、網址、重複字串。"""
import io, json, os, re, html as H

G = r"D:\_____325WWW______21站\oudzoo.com\generator"


def clean(s):
    s = s or ""
    # 先取 <a ...>顯示名</a> 的顯示名
    def repl(m):
        return m.group(1)
    s = re.sub(r"<a[^>]*>(.*?)</a>", repl, s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = H.unescape(s)
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"//commons\.wikimedia\.org\S*", " ", s)
    s = re.sub(r"^\s*(vi|en|zh|ja|ko|fr|de):", "", s.strip())
    s = re.sub(r"\s{2,}", " ", s).strip(" ,;·-")
    n = len(s)
    if n > 6 and n % 2 == 0 and s[: n // 2] == s[n // 2:]:
        s = s[: n // 2]
    return s


for f in ("stock2_credits.json", "stock_credits.json", "cat_credits.json"):
    p = os.path.join(G, f)
    rows = json.load(io.open(p, encoding="utf-8"))
    changed = 0
    for r in rows:
        old = r.get("artist") or ""
        new = clean(old) or "Wikimedia Commons 貢獻者"
        if new != old:
            r["artist"] = new
            changed += 1
    json.dump(rows, io.open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    dirty = [r for r in rows if "<" in (r.get("artist") or "") or "http" in (r.get("artist") or "")]
    lic = {}
    for r in rows:
        k = (r.get("license") or "?").split(" ")[0]
        lic[k] = lic.get(k, 0) + 1
    print(f, "cleaned:", changed, "dirty-left:", len(dirty), "licenses:", lic)
