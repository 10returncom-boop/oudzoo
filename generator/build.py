# -*- coding: utf-8 -*-
"""build.py — 沉香知識百科 靜態站產生器（oudzoo.com 根目錄）。
改 content_data.py 後重跑：python build.py
架構：三層 Dropdown MegaMenu、Sidebar Tree、右下 FAB、中間 Frame 版面、
麵包屑(BreadcrumbList)、TOC、日夜主題、Tag、全站搜尋、收藏、JSON-LD/SEO、
sitemap.xml、robots.txt。代表文章為全文，其餘為「建置中」骨架頁。"""
import os, json, html, math, datetime, re
from collections import Counter, defaultdict
import content_data as C
import titles_new as T

# 站點設定（部署時改成正式網域）
SITE = {
    "name": "沉香知識百科",
    "brand": "Oudzoo",
    "full": "Oudzoo 沉香知識百科",
    "tagline": "最貴的木頭",
    "slogan": "最神秘的味道",
    "home_title": "Oudzoo 沉香知識百科｜最神秘的味道｜最貴的木頭",
    "short": "沉香知識百科",
    "logo": "🪵",
    "url": "https://oudzoo.com",
    "desc": "Oudzoo 沉香知識百科｜最神秘的味道｜最貴的木頭。從樹脂到香韻，全站以「世界最齊全最詳細的分類」整理：沉香基礎、植物樹種、結香形成、產區品系（惠安系／星洲系）、品級品質（奇楠／沉水）、香品形式、品香香道、鑑賞辨偽、產業市場、法規保育、歷史文化與時事趨勢。",
    "kw": "沉香, 沉香百科, 沉香是什麼, 沉香分類, 奇楠, 惠安系, 星洲系, 沉香產區, 沉香樹種, 沉香結香, 沉香真假鑑別, 沉香品香, 沉香等級, 沉香味道, 沉香香氣, 最貴的木頭, 最神秘的味道, 沉香保存, 沉香文化",
    "appName": "Oudzoo 沉香百科",
    "themeKey": "oudzoo-agar-theme",
    "favKey": "oudzoo-agar-favs",
    "commentKey": "oudzoo-agar-comments",
}

# 分類→圖片資產（產生器自動對應 cat_<slug>.webp）
CAT_IMG = {
    "overview": "category-agarwood-basics", "botany": "category-agarwood-tree-species",
    "formation": "category-agarwood-resin-formation", "origin": "category-agarwood-origin-regions",
    "quality": "category-agarwood-grade-quality", "form": "category-agarwood-product-forms",
    "way": "category-agarwood-incense-ceremony", "appraisal": "category-agarwood-appraisal-fake",
    "industry": "category-agarwood-market-trade", "law": "category-agarwood-cites-law",
    "culture": "category-agarwood-history-culture", "news": "category-agarwood-news-trend",
}

def cat_img(c):
    return "assets/img/%s.webp" % CAT_IMG.get(c["slug"], "category-agarwood-basics")

BRAND_SVG = """<svg viewBox="0 0 48 48" class="brand-mark" role="img" aria-label="沉香標誌" aria-hidden="true">
  <circle cx="24" cy="24" r="21" fill="none" stroke="currentColor" stroke-width="1.3"/>
  <circle cx="24" cy="24" r="15.5" fill="none" stroke="currentColor" stroke-width=".7" opacity=".65"/>
  <path d="M24 34 v-12" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>
  <path d="M20 22 q-4.5 -3 -1 -7 M28 22 q4.5 -3 1 -7" stroke="currentColor" stroke-width="1.4" fill="none" opacity=".92" stroke-linecap="round"/>
  <circle cx="24" cy="8.6" r="1.7" fill="currentColor"/>
</svg>"""

def cat_top_tags(cid, k=4):
    cnt = Counter(t for a in by_cat[cid] for t in a["tags"])
    return cnt.most_common(k)

def cat_reps(cid, k=3):
    arts = by_cat[cid]
    full = [a for a in arts if not a.get("wip")]
    base = full or arts
    return base[:k]

def knowledge_table(pre=""):
    """首頁「知識含量超高」分類總覽表格（取代輻射圖譜）＋dropdown 篩選／排序／全文檢索。"""
    head = ('<div class="k-head-row"><span class="k-c">分類</span>'
            '<span class="k-r">實用文章</span>'
            '<span class="k-t">分類主題</span></div>')
    drop = (f'<div class="k-tools">'
            f'<input id="k-search" class="k-search" type="search" placeholder="全文檢索沉香…" aria-label="全文檢索">'
            f'<select id="k-cat" class="k-drop" aria-label="分類篩選">'
            f'<option value="">全部分類</option>' +
            "".join(f'<option value="{c["id"]}">{e(c["name"])}</option>' for c in C.CATEGORIES) +
            '</select>'
            f'<select id="k-sort" class="k-drop" aria-label="排序方式">'
            f'<option value="">預設排序</option>'
            f'<option value="name">分類名稱</option>'
            f'<option value="art">文章數多→少</option>'
            f'<option value="tag">主題數多→少</option>'
            f'</select></div>')
    rows = ""
    for i, c in enumerate(C.CATEGORIES):
        reps = cat_reps(c["id"])
        rep_html = "".join(
            f'<a class="k-rep" href="{pre}articles/{a["slug"]}.html">{e(a["t"])}</a>' for a in reps)
        tags = cat_top_tags(c["id"])
        tag_html = "".join(
            f'<a class="pill tag" href="{pre}search.html?q={e(t)}">#{e(t)}</a>' for t, _ in tags)
        art_n = len(by_cat[c["id"]])
        tag_n = len(set(t for a in by_cat[c["id"]] for t in a["tags"]))
        search_text = " ".join([c["name"], c["desc"], *[a["t"] for a in reps], *[t for t, _ in tags]])
        rows += f"""
<div class="k-row" data-cat="{c["id"]}" data-name="{e(c["name"])}" data-art="{art_n}" data-tag="{tag_n}" data-search="{e(search_text.lower())}">
  <div class="k-c"><div class="k-c-top"><span class="k-name">{e(c["name"])}</span></div>
    <div class="k-desc">{e(c["desc"])}</div></div>
  <div class="k-r">{rep_html}</div>
  <div class="k-t">{tag_html}</div>
</div>"""
    return (f'<div class="know-wrap"><div class="know-head"><h3>沉香知識分類總覽</h3></div>'
            f'{drop}{head}<div class="k-body" id="k-rows">{rows}</div></div>')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VER = "20261221G"  # 資源版本：改 CSS/JS 後務必升版，避免瀏覽器吃到舊檔
ARTICLES_OUT = os.path.join(ROOT, "articles")
CATEGORY_OUT = os.path.join(ROOT, "category")
TAGS_OUT = os.path.join(ROOT, "tags")
DATA_OUT = os.path.join(ROOT, "data")
BLOG_OUT = os.path.join(ROOT, "blog")
ASSETS_JS = os.path.join(ROOT, "assets", "js")
for d in (ARTICLES_OUT, CATEGORY_OUT, TAGS_OUT, DATA_OUT, BLOG_OUT):
    os.makedirs(d, exist_ok=True)

cat_by_id = {c["id"]: c for c in C.CATEGORIES}
articles = []
for a in C.A:
    a = dict(a)
    a["catName"] = cat_by_id[a["c"]]["name"]
    a["catSlug"] = cat_by_id[a["c"]]["slug"]
    a["grp"] = C.GROUPS.get(a["g"], a["g"])
    ov = T.TITLES.get(a["slug"])
    if ov:
        if ov.get("h1"):
            a["t"] = ov["h1"]
        if ov.get("h2") and a.get("secs"):
            secs = []
            used = {}
            for s in a["secs"]:
                s = dict(s)
                nh = ov["h2"].get(s.get("sid"))
                if isinstance(nh, (list, tuple)):
                    k = used.get(s["sid"], 0)
                    if k < len(nh):
                        s["h"] = nh[k]
                    used[s["sid"]] = k + 1
                elif nh:
                    s["h"] = nh
                secs.append(s)
            a["secs"] = secs
    articles.append(a)
by_slug = {a["slug"]: a for a in articles}
by_cat = defaultdict(list)
for a in articles:
    by_cat[a["c"]].append(a)

def cat_groups(cid):
    g = defaultdict(list)
    for a in by_cat[cid]:
        g[a["g"]].append(a)
    order = sorted(g.keys(), key=lambda k: (list(C.GROUPS.keys()).index(k) if k in C.GROUPS else 99, k))
    return [(k, g[k]) for k in order]

def article_plain_text(a):
    """把條目可讀正文組成純文字，用於字數與閱讀時間估算。"""
    buf = [a.get("s", "")]
    for sec in (a.get("secs") or []):
        buf.append(sec.get("h", ""))
        buf.extend(sec.get("paras") or [])
        for sub in (sec.get("subs") or []):
            buf.append(sub.get("h", ""))
            buf.extend(sub.get("paras") or [])
    for k in ("origin", "taste", "brew", "health", "form"):
        v = a.get(k)
        if v and v != "—":
            buf.append(v)
    return "".join(buf)


def article_word_count(a):
    return len("".join(ch for ch in article_plain_text(a) if not ch.isspace()))


def reading_minutes(a):
    return max(1, int(round(article_word_count(a) / 450.0)))


def prevnext_html(a):
    """同分類上一篇／下一篇（依 content_data 條目順序）。"""
    arts = by_cat[a["c"]]
    slugs = [o["slug"] for o in arts]
    i = slugs.index(a["slug"])
    prev = arts[i - 1] if i > 0 else None
    nxt = arts[i + 1] if i + 1 < len(arts) else None
    if not prev and not nxt:
        return ""
    left = (f'<a class="pn-item prev" href="{prev["slug"]}.html"><span class="pn-lab">← 上一篇</span>'
            f'<span class="pn-title">{e(prev["t"])}</span></a>') if prev else '<span class="pn-item empty"></span>'
    right = (f'<a class="pn-item next" href="{nxt["slug"]}.html"><span class="pn-lab">下一篇 →</span>'
             f'<span class="pn-title">{e(nxt["t"])}</span></a>') if nxt else '<span class="pn-item empty"></span>'
    return f'<nav class="prevnext no-print" aria-label="同分類前後篇">{left}{right}</nav>'


def share_html(url, title):
    """文章分享列：複製連結／LINE／Facebook／X／列印。"""
    from urllib.parse import quote
    u = quote(url, safe="")
    t = quote(title, safe="")
    return f"""<div class="share-row no-print" aria-label="分享本文">
  <span class="share-lab">分享</span>
  <button class="share-btn" data-copy="{e(url)}" title="複製本文連結">🔗 複製連結</button>
  <a class="share-btn" href="https://social-plugins.line.me/lineit/share?url={u}" target="_blank" rel="noopener nofollow" title="分享到 LINE">LINE</a>
  <a class="share-btn" href="https://www.facebook.com/sharer/sharer.php?u={u}" target="_blank" rel="noopener nofollow" title="分享到 Facebook">Facebook</a>
  <a class="share-btn" href="https://twitter.com/intent/tweet?url={u}&amp;text={t}" target="_blank" rel="noopener nofollow" title="分享到 X">X</a>
  <button class="share-btn" data-print="1" title="列印或存成 PDF">🖨️ 列印</button>
</div>"""


def related(a, n=4):
    scored = []
    tags = set(a["tags"])
    for o in articles:
        if o["slug"] == a["slug"]: continue
        s = len(tags & set(o["tags"])) + (2 if o["c"] == a["c"] else 0) + (1 if o["g"] == a["g"] else 0)
        if s > 0: scored.append((s, o))
    scored.sort(key=lambda x: -x[0])
    return [o for _, o in scored[:n]]

def e(s): return html.escape(str(s))

def head(title, desc, pre, path, schema=None, og_image=None, favicon=None):
    page_title = SITE["home_title"] if title == "首頁" else f"{title}｜{SITE['full']}"
    canon = SITE["url"] + "/" + path.lstrip("/")
    og_path = og_image or "assets/img/hero-agarwood-forest.webp"
    og_img = og_path if og_path.startswith("http") else SITE["url"] + "/" + og_path.lstrip("/")
    icon = favicon or "assets/favicon.svg"
    # AEO/GEO：統一補 WebPage + speakable 結構資料
    nodes = list(schema) if isinstance(schema, list) else ([schema] if schema else [])
    nodes.insert(0, {"@type": "WebPage", "name": page_title, "url": canon,
                     "inLanguage": "zh-Hant",
                     "isPartOf": {"@type": "WebSite", "name": SITE["full"], "url": SITE["url"] + "/"},
                     "speakable": {"@type": "SpeakableSpecification",
                                   "cssSelector": [".lead", ".k-desc", ".c-sum", ".article .lead"]}})
    meta = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#6b4a24">
<title>{e(page_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="keywords" content="{e(SITE['kw'])}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{e(canon)}">
<link rel="icon" type="image/svg+xml" href="{pre}{icon}">
<link rel="alternate icon" type="image/x-icon" href="{pre}assets/favicon/favicon.ico" sizes="16x16 32x32 48x48">
<link rel="apple-touch-icon" sizes="180x180" href="{pre}assets/favicon/apple-touch-icon.png">
<meta name="apple-mobile-web-app-title" content="{e(SITE['appName'])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{e(SITE['full'])}">
<meta property="og:title" content="{e(page_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{e(og_img)}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{e(SITE['full'] + '｜' + SITE['slogan']) if title == '首頁' else e(title + '｜' + SITE['name'])}">
<meta property="og:locale" content="zh_TW">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(page_title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{og_img}">
<link rel="preconnect" href="https://miaoda.feishu.cn" crossorigin>
<link href="https://miaoda.feishu.cn/fonts/css2?family=Noto+Serif+TC:wght@600;700&family=Noto+Sans+TC:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{pre}assets/css/style.css?v={VER}">
<script type="application/ld+json">{json.dumps(nodes, ensure_ascii=False)}</script>
</head>
<body>
<div id="read-progress"></div>
<div class="frame">
"""
    return meta

def footer(html_begin=True):
    # 放在 frame 內
    return ""

def breadcrumb_schema(pre, crumbs, items):
    path_items = []
    for label, url in crumbs:
        path_items.append({"@type": "ListItem", "position": len(path_items)+1,
                           "name": label,
                           **({"item": url if url.startswith("http") else SITE["url"] + "/" + url} if url else {})})
    if items is not None:
        return [{"@type": "BreadcrumbList", "itemListElement": path_items}] + items
    return [{"@type": "BreadcrumbList", "itemListElement": path_items}]

def header_html(pre):
    items = []
    for c in C.CATEGORIES:
        groups_html = ""
        for gid, arts in cat_groups(c["id"]):
            art_links = "".join(f'<li><a href="{pre}articles/{a["slug"]}.html">{e(a["t"])}</a></li>' for a in arts[:8])
            groups_html += (f'<div class="mega-group"><a class="mega-grp" '
                            f'href="{pre}category/{c["slug"]}.html#g-{gid}">{e(C.GROUPS.get(gid,gid))}</a>'
                            f'<ul>{art_links}</ul></div>')
        items.append(f"""
<div class="nav-item">
  <span class="nav-label"><span>{e(c["name"])}</span><span class="carat">▾</span></span>
  <div class="mega">
    <div class="mega-visual">
      <img src="{pre}{cat_img(c)}" alt="{e(c['name'])} 分類圖" loading="lazy">
      <span class="mega-cat-name">{e(c["name"])}</span>
    </div>
    <div class="mega-body">
      <div class="mega-head">
        <div class="mega-kicker">分類 CH.{e(str(C.CATEGORIES.index(c)+1).zfill(2))}</div>
        <div class="mega-desc">{e(c["desc"])}</div>
        <a class="mega-more" href="{pre}category/{c["slug"]}.html">查看全部分類 ›</a>
      </div>
      <div class="mega-grid">{groups_html}</div>
    </div>
  </div>
</div>""")
    items.append(f'<div class="nav-item nav-blog"><a class="nav-label" href="{pre}blog/">BLOG 專欄</a></div>')
    return f"""
<header class="site-header">
  <button class="hamburger" aria-label="選單"><span></span><span></span><span></span></button>
  <a class="brand" href="{pre}index.html">{BRAND_SVG}<span class="brand-text"><span class="brand-name">{e(SITE['brand'])}</span><span class="brand-sub">沉香知識百科 · AGARWOOD</span></span></a>
  <nav class="main-nav" aria-label="主選單">{''.join(items)}</nav>
  <div class="header-tools">
    <div class="search-box">
      <input type="search" placeholder="搜尋沉香知識… (/)" aria-label="搜尋">
      <div class="autocomplete"></div>
    </div>
    <button class="icon-btn fav-btn" title="我的收藏清單" data-fav-link="{pre}favorites.html"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8L12 17.2l-5.2 2.8 1-5.8L3.5 9.7l5.9-.9z" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linejoin="round"/></svg><span class="fav-count">0</span></button>
    <button class="icon-btn theme-btn" title="切換主題（淺/深/跟隨系統）" data-mark="auto">
      <svg class="ic-sun" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4L7 17M17 7l1.4-1.4" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
      <svg class="ic-moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8.5 8.5 0 0 1 9.5 4a8.5 8.5 0 1 0 10.5 10.5z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>
      <svg class="ic-auto" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 4a8 8 0 1 0 0 16 8 8 0 0 0 0-16zM12 4v16" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round"/></svg>
    </button>
  </div>
</header>
<nav class="drawer" aria-label="行動選單"><div class="drawer-inner"></div></nav>"""

def sidebar_html(pre, active_cat=None, active_slug=None):
    out = ['<aside class="sidebar"><h4>Oudzoo 分類導覽</h4><ul class="tree">']
    for c in C.CATEGORIES:
        open_cls = " open" if c["id"] == active_cat else ""
        sub = ""
        for gid, arts in cat_groups(c["id"]):
            grp_open = " open" if active_cat == c["id"] and any(a["slug"] == active_slug for a in arts) else ""
            links = "".join(
                f'<li><a href="{pre}articles/{a["slug"]}.html" class="{"current" if a["slug"]==active_slug else ""}">{e(a["t"])}</a></li>'
                for a in arts)
            sub += (f'<li class="tree-grp{grp_open}"><a class="tree-row grp-link" '
                    f'href="{pre}category/{c["slug"]}.html#g-{gid}">{e(C.GROUPS.get(gid,gid))}</a>'
                    f'<ul>{links}</ul></li>')
        out.append(f"""<li class="tree-item{open_cls}">
  <a class="tree-row" href="{pre}category/{c["slug"]}.html"><span class="twisty">▶</span>{e(c["name"])}</a>
  <ul>{sub}</ul></li>""")
    out.append("</ul>")
    out.append(f'<p class="side-link"><a href="{pre}blog/">📝 BLOG 專欄</a></p>')
    out.append(f'<p class="side-link"><a href="{pre}favorites.html">⭐ 我的收藏清單</a></p>')
    out.append(f'<p class="side-link"><a href="{pre}az.html">🔤 A–Z 索引</a></p>')
    out.append(f'<p class="side-link"><a href="{pre}tags/index.html">🏷️ 標籤總覽</a></p>')
    out.append(f'<p class="side-link"><a href="{pre}search.html">🔍 進階搜尋</a></p>')
    out.append(f'<p class="side-link"><a href="{pre}sitemap.xml">🗺️ 網站地圖</a></p>')
    out.append("</aside>")
    return "".join(out)

def breadcrumb(pre, crumbs):
    parts = [f'<a href="{pre}index.html">首頁</a>']
    for label, url in crumbs[:-1]:
        parts.append(f'<span class="sep">/</span><a href="{url}">{e(label)}</a>')
    label, _ = crumbs[-1]
    parts.append(f'<span class="sep">/</span><span class="here">{e(label)}</span>')
    return '<nav class="breadcrumb" aria-label="麵包屑">' + "".join(parts) + "</nav>"

def fab_html(pre):
    return f"""
<div class="fab-stack" aria-label="站內導航">
  <button class="fab" data-fab="back" title="回上一頁">↩</button>
  <button class="fab" data-fab="home" title="回首頁">🏠</button>
  <button class="fab" data-fab="top" title="回到頂部">↑</button>
</div>"""

def scripts(pre):
    return f"""
<script src="{pre}assets/js/config.js?v={VER}"></script>
<script src="{pre}assets/js/site-data.js?v={VER}"></script>
<script src="{pre}assets/js/api-adapter.js?v={VER}"></script>
<script src="{pre}assets/js/nav.js?v={VER}"></script>
<script src="{pre}assets/js/search.js?v={VER}"></script>
<script src="{pre}assets/js/app.js?v={VER}"></script>
</div><!-- /frame -->
</body></html>"""

FOOTER_TEXT = """<div class="foot-credit">規劃 ｜ 設計 ｜ 開發 ｜ 整合行銷 ：舒安境工作室 ／ 舒安境</div>
<div class="foot-contact">
  <a class="foot-link" href="https://line.me/R/ti/p/~331.today" aria-label="LINE 331.today">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3C6.6 3 2.2 6.8 2.2 11.4c0 4 3.1 7.3 7.4 8.2.3.1.7.3.6.9 0 .4-.2 1-.3 1.2-.1.4-.2 1 .8.5 4.4-2.6 6-3.6 7.3-4.6C19.9 15.8 21.8 13.8 21.8 11.4 21.8 6.8 17.4 3 12 3z" fill="currentColor"/><path d="M8.4 9.9H7v-2.4h1.4zM11 9.9H9.6V6.3H11zM13.6 9.9h-1.4V6.3h1.4zM16.2 9.9h-1.4V7.5h1.4z" fill="#fff"/></svg>
    <span>331.today</span></a>
  <a class="foot-link" href="tel:+886968222201" aria-label="電話 0968-222201">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 10.8c1.4 2.8 3.8 5.2 6.6 6.6l2.2-2.2c.3-.3.7-.4 1-.2 1.2.4 2.4.6 3.6.6.6 0 1 .4 1 1V20c0 .6-.4 1-1 1C10.6 21 3 13.4 3 4c0-.6.4-1 1-1h3.5c.6 0 1 .4 1 1 0 1.2.2 2.4.6 3.6.1.3 0 .7-.2 1z" fill="currentColor"/></svg>
    <span>0968-222201</span></a>
  <a class="foot-link" href="mailto:10return.com@gmail.com" aria-label="電子郵件 10return.com@gmail.com">
    <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 4H4a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V6a2 2 0 0 0-2-2zM4 6h16v1.4l-8 5.2-8-5.2V6zm0 12v-6.2l8 5.2 8-5.2V18z" fill="currentColor"/></svg>
    <span>10return.com@gmail.com</span></a>
</div>
<div class="foot-disc">免責聲明：本站內容僅供參考與資訊交流之用，不構成任何投資建議，亦不作為醫療、法律或專業判斷之依據。</div>
<div class="foot-meta">沉香知識百科 · 資料驅動靜態站 · <a href="sitemap.xml">網站地圖</a></div>"""

def site_footer(pre="", extra=""):
    # 頁尾的 sitemap 連結需依頁面深度補相對路徑（子目錄頁曾誤指 sitemap.xml）
    foot = FOOTER_TEXT.replace('href="sitemap.xml"', f'href="{pre}sitemap.xml"')
    foot = foot.replace('網站地圖</a>', f'網站地圖</a> · <a href="{pre}credits.html">圖片授權與來源</a>')
    return f'<footer class="site-footer"><div class="frame-inner">{foot}{extra}</div></footer>'

def article_sections(a):
    """回傳 [(sid, title, html), ...]；無全文欄位時回傳建置中區段。
    若文章帶有 secs（段落式正文），直接依 secs 渲染：每個 sec 包成
    <section id=sid><h2>h</h2><p>…</p><h3>sub</h3><p>…</p></section>，
    TOC 由 secs 的 h 自動產出；s 保留作為 lead 概述。"""
    secs_data = a.get("secs")
    if secs_data:
        secs = []
        if a.get("s", "—") != "—":
            secs.append(("overview", "", f"<p class='lead'>{e(a['s'])}</p>"))
        for i, sec in enumerate(secs_data):
            sid = "".join(ch for ch in (sec.get("sid") or f"sec{i+1}") if ch.isalnum() or ch in "-_") or f"sec{i+1}"
            title = sec.get("h") or ""
            html_parts = []
            for p in sec.get("paras", []):
                html_parts.append(f"<p>{e(p)}</p>")
            for sub in sec.get("subs", []):
                html_parts.append(f"<h3>{e(sub.get('h', ''))}</h3>")
                for p in sub.get("paras", []):
                    html_parts.append(f"<p>{e(p)}</p>")
            secs.append((sid, title, "".join(html_parts)))
        return secs
    if a.get("wip"):
        return [("overview", "", f"<p class='lead'>{e(a['s'])}</p>"),
                ("building", "本條目建置中", (
                    "<p>此條目已納入本站「世界最齊全最詳細」分類樹，詳細內容正在撰寫中，"
                    "將陸續補齊產區特徵、香韻、品香建議、功效保存等章節。</p>"
                    "<ul class='plan'><li>此為分類樹中的預訂條目</li>"
                    "<li>標籤：" + "、".join(e(t) for t in a["tags"]) + "</li>"
                    "<li>對應分類：" + e(a["catName"]) + " · " + e(a["grp"]) + "</li></ul>"))]
    secs = []
    if a["s"] != "—": secs.append(("overview", "", f"<p class='lead'>{e(a['s'])}</p>"))
    if a.get("origin") and a["origin"] != "—": secs.append(("origin", "產區／來源", f"<p>{e(a['origin'])}</p>"))
    if a.get("taste") and a["taste"] != "—": secs.append(("taste", "香韻特徵", f"<p>{e(a['taste'])}</p>"))
    if a.get("brew") and a["brew"] != "—": secs.append(("brew", "品香建議", f"<p>{e(a['brew'])}</p>"))
    if a.get("health") and a["health"] != "—": secs.append(("health", "功效與保存", f"<p>{e(a['health'])}</p>"))
    if a.get("form") and a["form"] != "—": secs.append(("form", "香品形式", f"<p>{e(a['form'])}</p>"))
    if not secs:
        secs.append(("overview", "", f"<p class='lead'>{e(a['s'])}</p>"))
    return secs

# ===== 授權圖片（Wikimedia Commons：CC0 / CC BY / CC BY-SA）=====
try:
    import json as _json
    _CREDITS = {c["file"].split("/")[-1].rsplit(".", 1)[0]: c for c in
                _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock_credits.json"), encoding="utf-8"))}
except Exception:
    _CREDITS = {}

_STOCK_BY_SLUG = {
    "what-is-agarwood": "agarwood-kyara-highresin-closeup", "agarwood-not-wood": "agarwood-infected-resin-crosssection",
    "agarwood-vs-sandalwood": "agarwood-chips-wooden-tray", "agarwood-name": "agarwood-ancient-woodcut-illustration",
    "resin-formation": "agarwood-trunk-split-resin-band", "injury-resin": "agarwood-crassna-trunk-wound",
    "fungus-resin": "agarwood-trunk-cross-section-resin", "resin-time": "agarwood-infected-resin-crosssection",
    "why-precious": "agarwood-kyara-highresin-closeup", "agarwood-status": "agarwood-tianjin-museum-entrance",
    "thymelaeaceae": "agarwood-leaf-closeup-veins", "aquilaria-genus": "agarwood-leaf-specimen-plate",
    "gyrinops-genus": "agarwood-malaccensis-tree-leaves", "aquilaria-malaccensis": "agarwood-malaccensis-tree-leaves",
    "aquilaria-crassna": "agarwood-crassna-trunk-wound", "aquilaria-sinensis": "agarwood-sinensis-whole-tree",
    "aquilaria-filaria": "agarwood-leaf-specimen-plate", "aquilaria-hirta": "agarwood-indonesia-forest-search",
    "aquilaria-beccariana": "agarwood-tree-fruit-pod", "agarwood-species": "agarwood-tree-fruit-pod",
    "tree-habitat": "agarwood-plantation-guided-tour", "endangered-tree": "agarwood-seedling-nursery",
    "live-resin": "agarwood-trunk-cross-section-resin", "ripe-resin": "agarwood-infected-resin-crosssection", "fallen-tree": "agarwood-trunk-split-resin-band",
    "water-sink": "agarwood-slice-resin-lines", "soil-sink": "agarwood-trunk-split-resin-band", "sand-sink": "agarwood-museum-specimen-labels",
    "resin-kinds": "agarwood-indonesia-andaman-display", "insect-hole": "agarwood-trunk-cross-section-resin", "artificial-resin": "agarwood-plantation-researcher-check",
    "hui-an-system": "agarwood-vietnam-wood-lot", "star-island-system": "agarwood-malaysia-shop-signboard", "two-systems": "agarwood-malaysia-chip-display-box",
    "vietnam-agarwood": "agarwood-vietnam-wood-lot", "nha-trang": "agarwood-vietnam-display-lot",
    "fusen-red-soil": "agarwood-museum-specimen-labels", "hue-agarwood": "agarwood-vietnam-resin-cross-section",
    "quang-binh": "agarwood-nhatrang-tower-landmark", "khang-hoa": "agarwood-vietnam-khanhhoa-museum",
    "hainan-agarwood": "agarwood-sinensis-whole-tree", "guangdong-agarwood": "agarwood-hongkong-sinensis-sign",
    "yunnan-agarwood": "agarwood-leaf-specimen-plate", "taiwan-agarwood": "agarwood-hongkong-sinensis-sign",
    "cambodia-agarwood": "agarwood-crassna-trunk-wound", "laos-agarwood": "agarwood-crassna-trunk-wound",
    "myanmar-agarwood": "agarwood-malaccensis-tree-leaves", "thailand-agarwood": "agarwood-thailand-chiangmai-tree",
    "indonesia-agarwood": "agarwood-indonesia-forest-search", "kalimantan": "agarwood-indonesia-andaman-display",
    "daraq-agarwood": "agarwood-auction-preview-lot", "manilau": "agarwood-chips-wooden-tray", "aceh": "agarwood-indonesia-forest-search",
    "ilian-papua": "agarwood-plantation-guided-tour", "malaysia-east": "agarwood-malaysia-matang-signboard", "malaysia-west": "agarwood-malaysia-plantation-signboard",
    "brunei": "agarwood-brunei-arboretum-sign", "india-agarwood": "agarwood-india-assam-sanchi-tree", "bangladesh-agarwood": "agarwood-india-munnar-plant",
    "qi-nan-overview": "agarwood-kyara-highresin-closeup", "white-qi-nan": "agarwood-museum-specimen-labels", "green-qi-nan": "agarwood-grading-display-board",
    "purple-qi-nan": "agarwood-carved-ornament", "yellow-qi-nan": "agarwood-pressed-slice-sheet", "black-qi-nan": "agarwood-museum-wood-specimen",
    "sinking-grade": "agarwood-pressed-slice-sheet", "nine-parts-sink": "agarwood-carved-ornament", "floating-grade": "agarwood-chips-wooden-tray",
    "oil-content": "agarwood-museum-wood-specimen", "oil-line": "agarwood-slice-resin-lines",
    "raw-wood": "agarwood-chips-wooden-tray", "bead-material": "agarwood-auction-preview-lot", "fragments": "agarwood-chips-wooden-tray",
    "agarwood-beads": "agarwood-beads-mala-necklace", "buddha-beads": "agarwood-bead-workshop-1918",
    "agarwood-powder": "agarwood-powder-stall-closeup", "incense-stick": "agarwood-incense-stick-holder",
    "coil-cone": "agarwood-excavated-incense-mud", "incense-pill": "agarwood-kodo-incense-balls-tray",
    "incense-seal": "agarwood-kodo-tool-set", "incense-brand": "agarwood-makie-incense-box",
    "carving-agarwood": "agarwood-carved-ornament", "agarwood-slice": "agarwood-pressed-slice-sheet",
    "agarwood-oil": "agarwood-oil-distillation-craft", "agarwood-paste": "agarwood-essential-oil-bottle",
    "appreciation-ways": "agarwood-kodo-tool-set", "indirect-heating": "agarwood-kodo-incense-balls-tray",
    "electric-heating": "agarwood-kodo-censer-tatami", "direct-burn": "agarwood-direct-burning-flame", "smell-raw": "agarwood-chips-wooden-tray",
    "incense-seat": "agarwood-kodo-seat-tools", "agarwood-kodo-censer-tatami": "agarwood-kodo-seat-tools",
    "song-incense": "agarwood-kodo-painting-scroll", "japan-kodo": "agarwood-makie-box-pine-pattern",
    "religious-incense": "agarwood-rope-incense-tibetan", "incense-health": "agarwood-powder-stall-closeup",
    "home-incense": "agarwood-incense-stick-holder", "tea-incense": "agarwood-leaf-closeup-veins",
    "how-to-identify": "agarwood-grading-display-board", "look-grain": "agarwood-slice-resin-lines",
    "smell-identify": "agarwood-auction-preview-lot", "water-test": "agarwood-soak-water-test", "burn-test": "agarwood-direct-burning-flame",
    "oil-judge": "agarwood-kyara-highresin-closeup", "grade-identify": "agarwood-grading-display-board",
    "fake-agarwood": "agarwood-pressed-slice-sheet", "pressed-oil": "agarwood-slice-resin-lines", "medicine-sink": "agarwood-museum-wood-specimen",
    "origin-fake": "agarwood-auction-preview-lot", "agarwood-price": "agarwood-auction-preview-lot",
    "auction-market": "agarwood-hongkong-auction-preview", "collection-investment": "agarwood-carved-ornament",
    "buy-guide": "agarwood-malaysia-chip-display-box", "certificate": "agarwood-grading-display-board", "beginner-guide": "agarwood-vietnam-wood-lot",
    "storage": "agarwood-malaysia-chip-display-box", "curing": "agarwood-museum-wood-specimen", "appraiser": "agarwood-hongkong-auction-preview",
    "cites-conservation": "agarwood-plantation-researcher-check", "endangered": "agarwood-seedling-nursery", "sustainable": "agarwood-plantation-guided-tour",
    "trade-regulation": "agarwood-malaysia-chip-display-box", "export-rule": "agarwood-vietnam-wood-lot",
    "agarwood-history": "agarwood-ancient-woodcut-illustration", "silk-road": "agarwood-hongkong-sheungwan-shop", "royal-agarwood": "agarwood-makie-box-full-set",
    "agarwood-tcm": "agarwood-museum-wood-specimen", "agarwood-literature": "agarwood-ancient-woodcut-illustration",
    "agarwood-zen": "agarwood-kodo-seat-tools", "modern-use": "agarwood-essential-oil-bottle",
    "incense-civilization": "agarwood-kodo-painting-scroll", "middle-east-oud": "agarwood-middleeast-incense-stall",
    "oud-perfume": "agarwood-oil-distillation-craft", "agarwood-tea": "agarwood-leaf-closeup-veins",
    "incense-sachet": "agarwood-kodo-folded-paper", "agarwood-pillow": "agarwood-powder-stall-closeup",
    "agarwood-cultivation": "agarwood-plantation-guided-tour", "gcms-analysis": "agarwood-oil-distillation-craft",
    "grading-standards": "agarwood-grading-display-board", "bead-size-count": "agarwood-beads-mala-necklace",
    "trade-contract": "agarwood-hongkong-auction-preview",
    # 2026 時事衍生文章
    "customs-seizures-2026": "agarwood-beads-mala-necklace", "qinan-auction-2026": "agarwood-auction-preview-lot",
    "hainan-plantation-2026": "agarwood-plantation-guided-tour", "guangdong-cites-export-2026": "agarwood-sinensis-whole-tree",
    "india-agarwood-2026": "agarwood-india-assam-sanchi-tree", "philippines-agarwood-2026": "agarwood-seedling-nursery",
    "malaysia-mycites-2026": "agarwood-malaysia-shop-signboard", "science-sinking-density-2026": "agarwood-grading-display-board",
    "fungal-induction-2026": "agarwood-infected-resin-crosssection", "gcms-origin-2026": "agarwood-powder-stall-closeup",
}

try:
    _CRED2 = {c["key"]: c for c in
              _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock2_credits.json"), encoding="utf-8"))}
except Exception:
    _CRED2 = {}

# ===== 2026-12 新圖庫：Wikimedia Commons 器物／文化 + iNaturalist 現地植株（皆為可商用授權）=====
try:
    _CRED3 = {c["key"]: c for c in
              _json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_credits.json"), encoding="utf-8"))}
except Exception:
    _CRED3 = {}
# 新圖庫逐篇覆蓋既有對應，解掉「同一張圖被多篇文章共用」
for _c3 in _CRED3.values():
    if _c3.get("slug"):
        _STOCK_BY_SLUG[_c3["slug"]] = _c3["key"]

_STOCK_BY_GROUP = {
    "base": "agarwood-resin-infection-cut", "resin": "agarwood-resin-infection-cut", "state": "agarwood-resin-infection-cut",
    "bury": "agarwood-kyara-resin-macro", "special": "agarwood-resin-infection-cut", "system": "agarwood-wood-specimen-board",
    "thymel": "agarwood-sinensis-tree-stand", "species": "agarwood-malaccensis-tree-stand", "habitat": "agarwood-seedling-planting",
    "value": "agarwood-kyara-resin-macro", "qinan": "agarwood-kyara-resin-macro", "sinking": "agarwood-kyara-resin-macro",
    "oil": "agarwood-oil-extraction-closeup", "raw": "agarwood-wood-specimen-board", "beads": "agarwood-wood-specimen-board",
    "keep": "agarwood-wood-specimen-board", "vietnam": "agarwood-crassna-tree-stand", "china": "agarwood-sinensis-tree-stand",
    "indochina": "agarwood-crassna-tree-stand", "indonesia": "agarwood-malaccensis-tree-stand", "malaysia": "agarwood-malaccensis-tree-stand",
    "others": "agarwood-leaves-macro", "incense": "agarwood-burning-flame-test", "method": "agarwood-burning-flame-test",
    "kodo": "agarwood-burning-flame-test", "craft": "agarwood-wood-specimen-board", "apply": "agarwood-burning-flame-test",
    "fake": "agarwood-resin-infection-cut", "identify": "agarwood-leaves-macro", "buy": "agarwood-wood-specimen-board",
    "market": "agarwood-kyara-resin-macro", "industry": "agarwood-wood-specimen-board", "law": "agarwood-sinensis-tree-stand",
    "conserve": "agarwood-seedling-planting", "history": "agarwood-wood-specimen-board", "culture": "agarwood-burning-flame-test",
    "culture2": "agarwood-burning-flame-test", "policy": "agarwood-malaysia-shop-signboard", "market2": "agarwood-hongkong-auction-preview",
    "science": "agarwood-grading-display-board", "supply": "agarwood-seedling-nursery",
}

def art_credit(a):
    """回傳某篇文章對應的圖片授權資料（先查逐篇對應，再退回分類對應）。"""
    k2 = _STOCK_BY_SLUG.get(a.get("slug"))
    if k2:
        for _d in (_CRED3, _CRED2, _CREDITS):
            if k2 in _d:
                return _d[k2]
    key = _STOCK_BY_GROUP.get(a.get("g"), "agarwood-wood-specimen-board")
    c = _CREDITS.get(key)
    if c:
        return c
    return next(iter(_CREDITS.values()), None)


def art_thumb(a, pre=""):
    """文章卡片縮圖（沿用文章內配圖）。"""
    c = art_credit(a)
    if not c:
        return ""
    return (f'<span class="card-thumb"><img src="{pre}{c["file"].lstrip("/")}" '
            f'alt="{e(c["caption"])}" loading="lazy" width="800" height="500"></span>')


def stock_figure(a, pre="../"):
    c = art_credit(a)
    if not c:
        return ""
    lic = c["license"]
    artist = clean_artist(c.get("artist") or "") or "Wikimedia Commons 貢獻者"
    if len(artist) > 46:
        artist = artist[:44] + "…"
    src_name = "iNaturalist" if "inaturalist" in (c.get("source") or "") else "Wikimedia Commons"
    return (f'<figure class="stock-fig"><img src="{pre}{c["file"].lstrip("/")}" alt="{e(c["caption"])}" loading="lazy" '
            f'width="1400" height="933">'
            f'<figcaption>{e(c["caption"])}<span class="credit">圖／{e(artist)}，'
            f'<a href="{c["source"]}" target="_blank" rel="noopener nofollow">{e(lic)}</a>，'
            f'經 {src_name}（本站僅裁切與縮放，未另加改作）</span></figcaption></figure>')

def render_article(a):
    pre = "../"
    cat = cat_by_id[a["c"]]
    secs = article_sections(a)
    if secs and secs[0][0] == "overview":
        _fig = stock_figure(a, pre)
        if _fig:
            secs[0] = (secs[0][0], secs[0][1], secs[0][2] + _fig)
    elif secs:
        # 首節不是 overview 的文章，圖片放在正文最前面（不另設標題，避免套版感）
        _fig = stock_figure(a, pre)
        if _fig:
            secs.insert(0, ("figure-lead", "", _fig))
    toc = "".join(f'<li><a href="#{sid}">{e(title)}</a></li>' for sid, title, _ in secs if title)
    body = "".join(f'<section id="{sid}">' + (f'<h2>{e(title)}</h2>' if title else "") + f'{content}</section>' for sid, title, content in secs)
    pills = f'<span class="pill grp">{e(a["grp"])}</span>'
    pills += "".join(f'<a class="pill tag" href="{pre}search.html?q={e(t)}">#{e(t)}</a>' for t in a["tags"])
    if a.get("wip"):
        pills += '<span class="pill wip">建置中</span>'
    rel = related(a)
    rel_html = "".join(
        f'<a class="card" href="{pre}articles/{r["slug"]}.html"><div class="c-cat">{e(r["catName"])}</div>'
        f'<div class="c-title">{e(r["t"])}</div><div class="c-sum">{e(r["s"][:48])}…</div></a>' for r in rel)
    url = SITE["url"] + f"/articles/{a['slug']}.html"
    words = article_word_count(a)
    mins = reading_minutes(a)
    # meta description：摘要過短時，用正文第一段自然句子補足（不拼章節標題，避免套版感）
    def _clip(txt, limit):
        """在句末（次之為逗號）處收尾，避免描述斷在半句話。"""
        if len(txt) <= limit:
            return txt if txt[-1:] in "。！？" else txt.rstrip("，、；：") + "。"
        cut = txt[:limit]
        epos = max(cut.rfind(x) for x in "。！？")
        if epos > 20:
            return cut[:epos + 1]
        cpos = max(cut.rfind(x) for x in "，、；")
        if cpos > 20:
            return cut[:cpos] + "。"
        return cut.rstrip("，、；：") + "。"

    meta_desc = a["s"].strip()
    if len(meta_desc) < 78:
        fill = ""
        for _, _t, _h in secs[1:]:
            for pp in re.findall(r"<p[^>]*>(.*?)</p>", _h, re.S):
                pp = re.sub(r"<[^>]+>", "", pp).strip()
                if len(pp) >= 24:
                    fill = pp
                    break
            if fill:
                break
        meta_desc = meta_desc.rstrip("。.") + "。"
        room = 168 - len(meta_desc)
        if fill and room > 24:
            meta_desc += _clip(fill, room)
        if len(meta_desc) < 78:
            meta_desc += "Oudzoo 沉香知識百科整理產區、等級、品香與市場的實用知識。"
    meta_desc = re.sub(r"[ \t\r\n]+", " ", meta_desc).strip()
    if len(meta_desc) > 156:
        meta_desc = _clip(meta_desc, 156)
    schema = breadcrumb_schema(pre, [(cat['name'], f"category/{cat['slug']}.html"), (a['t'], None)], [
        {"@type": "Article",
         "headline": a["t"], "description": a["s"],
         "mainEntityOfPage": url,
         "inLanguage": "zh-Hant",
         "articleSection": [cat["name"], a["grp"]],
         "keywords": ", ".join(a["tags"]),
         "wordCount": words,
         "image": SITE["url"] + "/assets/img/hero-agarwood-forest.webp",
         "author": {"@type": "Organization", "name": SITE["name"]},
         "publisher": {"@type": "Organization", "name": SITE["name"]},
         "datePublished": datetime.date.today().isoformat(),
         "dateModified": datetime.date.today().isoformat()}
    ])
    crumb = [(cat['name'], pre+'category/'+cat['slug']+'.html'), (a['t'], None)]
    h = head(a["t"], meta_desc, pre, f"articles/{a['slug']}.html", schema,
             og_image=f"assets/og/og-agarwood-category-{cat['slug']}.jpg",
             favicon=f"assets/favicon/cat_{cat['slug']}.svg") + header_html(pre)
    h += '<div class="layout">'
    h += sidebar_html(pre, a["c"], a["slug"])
    h += f"""<main class="article">
    <script>window.__PAGE__ = {{slug:"{a['slug']}", cat:"{a['c']}"}};</script>
    {breadcrumb(pre, crumb)}
    <h1>{e(a['t'])}</h1>
    <div class="meta-row">{pills}
      <button class="fav-toggle" data-slug="{a['slug']}" data-title="{e(a['t'])}">☆ 收藏</button>
    </div>
    {share_html(url, a['t'])}
    {body}
    {prevnext_html(a)}
    <div class="version-box no-print">
      <strong>🕘 版本紀錄</strong>
      <ul><li>v1.0 · {datetime.date.today().isoformat()} · 初版建立</li></ul>
      <button class="btn print-btn no-print">🖨️ 匯出 PDF / 列印</button>
    </div>
    <section class="related no-print">
      <h3>📚 相關文章</h3>
      <div class="card-grid">{rel_html}</div>
    </section>
    <section class="discussion no-print" id="comments">
      <strong>💬 討論區</strong>
      <div class="comment-list"></div>
      <textarea placeholder="留言討論這篇沉香知識…"></textarea>
      <div style="margin-top:8px"><button class="btn">送出留言</button></div>
    </section>
    </main>"""
    h += f'<aside class="toc"><h4>本頁目錄</h4><ol>{toc}</ol></aside>'
    h += "</div>" + site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(ARTICLES_OUT, a["slug"] + ".html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_category(c, per_page=24):
    pre = "../"
    arts = by_cat[c["id"]]
    pages = max(1, math.ceil(len(arts) / per_page))
    for pg in range(pages):
        page_arts = arts[pg*per_page:(pg+1)*per_page]

        def _card(a):
            return (f'<a class="card art-card" href="{pre}articles/{a["slug"]}.html">'
                    + art_thumb(a, pre)
                    + f'<div class="c-cat">{e(a["grp"])}</div>'
                    f'<div class="c-title">{e(a["t"])}</div><div class="c-sum">{e(a["s"][:56])}…</div>'
                    + ('<span class="wip-mark">建置中</span>' if a.get("wip") else '')
                    + f'<button class="fav-btn-card" data-slug="{a["slug"]}" data-title="{e(a["t"])}">☆</button></a>')

        # 依主題分組呈現：側欄／mega 選單的子分類可直接跳到對應區塊
        grp_order = [gid for gid, _ in cat_groups(c["id"])]
        buckets = {gid: [] for gid in grp_order}
        for a in page_arts:
            buckets.setdefault(a["g"], []).append(a)
        blocks = []
        ordered = [g for g in grp_order + [x for x in buckets if x not in grp_order] if buckets.get(g)]
        # 只有 1 篇的組排到最後，避免右側大片留白（維持原本相對順序）
        for gid in [g for g in ordered if len(buckets[g]) > 1] + [g for g in ordered if len(buckets[g]) == 1]:
            group_arts = buckets.get(gid) or []
            if not group_arts:
                continue
            inner = "".join(_card(a) for a in group_arts)
            blocks.append(
                f'<section class="grp-sec" id="g-{gid}">'
                f'<h2 class="grp-h">{e(C.GROUPS.get(gid, gid))}'
                f'<span class="grp-n">{len(group_arts)} 篇</span></h2>'
                f'<div class="card-grid">{inner}</div></section>')
        cards = "".join(blocks)
        if pages > 1:
            page_links = []
            for i in range(pages):
                if i == pg:
                    page_links.append(f'<span class="pg cur">{i+1}</span>')
                else:
                    fn = f"category/{c['slug']}.html" if i == 0 else f"category/{c['slug']}-p{i+1}.html"
                    page_links.append(f'<a class="pg" href="{pre}{fn}">{i+1}</a>')
            pagi = f'<nav class="pagination" aria-label="分頁">{"".join(page_links)}</nav>'
        else:
            pagi = ""
        url = SITE["url"] + f"/category/{c['slug']}.html" if pg == 0 else SITE["url"] + f"/category/{c['slug']}-p{pg+1}.html"
        schema = breadcrumb_schema(pre, [(c['name'], None)], [
            {"@type": "CollectionPage", "name": c["name"], "description": c["desc"],
             "url": url, "mainEntity": {"@type": "ItemList", "numberOfItems": len(arts),
             "itemListElement": [{"@type": "ListItem", "position": i+1,
                 "url": SITE["url"] + f"/articles/{a['slug']}.html"} for i, a in enumerate(arts)]}}
        ])
        cat_desc = (f"{c['name']}分類共收錄 {len(arts)} 篇沉香知識：{c['desc']}"
                    f"由 Oudzoo 沉香知識百科系統整理，附主題標籤與相關文章。")
        h = head(f"{c['name']}（第 {pg+1}/{pages} 頁）" if pages > 1 else c["name"], cat_desc, pre,
                 f"category/{c['slug']}.html" if pg == 0 else f"category/{c['slug']}-p{pg+1}.html", schema,
                 og_image=f"assets/og/og-agarwood-category-{c['slug']}.jpg",
                 favicon=f"assets/favicon/cat_{c['slug']}.svg") + header_html(pre)
        h += '<div class="layout">' + sidebar_html(pre, c["id"])
        h += f"""<main class="page-card">
        {breadcrumb(pre, [(c['name'], None)])}
        <h1>{e(c['name'])}</h1>
        <p class="lead">{e(c['desc'])}</p>
        <div class="card-grid">{cards}</div>
        {pagi}
        </main><aside class="toc"></aside></div>"""
        h += site_footer(pre) + fab_html(pre) + scripts(pre)
        fn = f"{c['slug']}.html" if pg == 0 else f"{c['slug']}-p{pg+1}.html"
        with open(os.path.join(CATEGORY_OUT, fn), "w", encoding="utf-8") as f:
            f.write(h)

def render_category_index():
    """category/index.html：全部分類概覽（含每類代表條目）。"""
    pre = "../"
    cards = "".join(
        f'<a class="card cat-card" href="{pre}category/{c["slug"]}.html">'
        f'<div class="cat-img"><img src="{pre}{cat_img(c)}" alt="{e(c["name"])}" loading="lazy"></div>'
        f'<div class="c-body"><div class="c-kicker">分類 CH.{e(str(C.CATEGORIES.index(c)+1).zfill(2))}</div>'
        f'<div class="c-title">{e(c["name"])}</div><div class="c-sum">{e(c["desc"])}</div>'
        f'</div></a>' for c in C.CATEGORIES)
    schema = breadcrumb_schema(pre, [("分類總覽", None)], None)
    h = head("分類總覽", "沉香 11 大分類總覽：基礎、植物樹種、結香形成、產區品系、品級品質、香品形式、品香香道、鑑賞辨偽、產業市場、法規保育與歷史文化，共 141 篇條目。",
             pre, "category/index.html", schema,
             og_image="assets/og/og-agarwood-category.jpg", favicon="assets/favicon/category.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("分類總覽",None)])}
      <h1>全部分類</h1>
      <p class="lead">本站以「世界最齊全最詳細」為目標，將沉香知識拆為多個面向與條目，並依此建立分類樹。</p>
      <div class="cat-grid">{cards}</div></main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(CATEGORY_OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_blog():
    """blog/index.html：BLOG 專欄。以分類分節列出全站文章，SEO 友善（純靜態、無需 JS）。"""
    pre = "../"
    chips = [f'<a class="blog-chip" href="#all">全部條目</a>']
    secs = []
    for i, c in enumerate(C.CATEGORIES):
        arts = sorted(by_cat[c["id"]], key=lambda a: a["t"])
        chips.append(f'<a class="blog-chip" href="#cat-{c["slug"]}">{e(c["name"])}</a>')
        cards = "".join(
            f'<a class="blog-card" href="{pre}articles/{a["slug"]}.html">'
            + art_thumb(a, pre)
            + f'<span class="b-cat">{e(a["catName"])} · {e(a["grp"])}</span>'
            + f'<span class="b-title">{e(a["t"])}</span>'
            + f'<span class="b-sum">{e(a["s"][:86])}…</span>'
            + f'<span class="b-more">閱讀全文 →</span></a>'
            for a in arts)
        secs.append(f"""<section class="blog-sec" id="cat-{c["slug"]}">
      <div class="blog-sec-head"><h2><span class="b-no">CH.{str(i+1).zfill(2)}</span>{e(c["name"])}</h2>
        <a class="b-more" href="{pre}category/{c["slug"]}.html">分類頁 ›</a></div>
      <p class="blog-sec-desc">{e(c["desc"])}</p>
      <div class="blog-grid">{cards}</div></section>""")
    schema = breadcrumb_schema(pre, [("BLOG 專欄", None)], None)
    h = head("BLOG 專欄",
             f"Oudzoo 沉香知識百科 BLOG 專欄：依序整理沉香基礎、植物樹種、結香形成、產區品系、品級品質、香品形式、品香香道、鑑賞辨偽、產業市場、法規保育與歷史文化，每一篇都是可查證的完整說明。",
             pre, "blog/", schema,
             og_image="assets/og/og-agarwood-articles.jpg", favicon="assets/favicon/articles.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card blog-page">{breadcrumb(pre,[("BLOG 專欄",None)])}
      <h1>BLOG 專欄</h1>
      <p class="lead">沉香不是一款商品，而是一整套從樹、菌、土、時間到火候的知識。這裡依分類整理全站條目，
      每篇都有目錄、段落與可查證的產區與術語說明，適合從第一篇順著讀，也適合帶著問題直接跳進去。</p>
      <div class="blog-chips" id="all">{''.join(chips)}</div>
      {''.join(secs)}
      <p style="margin-top:30px"><a class="btn" href="{pre}articles/index.html">A–Z 全部條目</a>
         &nbsp;<a class="btn ghost" href="{pre}category/index.html">分類總覽</a>
         &nbsp;<a class="btn ghost" href="{pre}search.html">進階搜尋</a></p></main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(BLOG_OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_articles_index():
    """articles/index.html：全站條目 A–Z 總覽。"""
    pre = "../"
    rows = "".join(
        f'<a class="az-item" href="{pre}articles/{a["slug"]}.html"><span class="az-t">{e(a["t"])}</span>'
        f'<span class="az-c">{e(a["catName"])} · {e(a["grp"])}</span></a>' for a in sorted(articles, key=lambda x: x["t"]))
    schema = breadcrumb_schema(pre, [("全部條目", None)], None)
    h = head("全部條目", "沉香知識百科全部條目 A–Z 一覽，共 141 篇：依首字排序、標示分類與子主題，可快速跳轉沉香基礎、樹種、產區、品級、香品與辨偽等內容。",
             pre, "articles/index.html", schema,
             og_image="assets/og/og-agarwood-articles.jpg", favicon="assets/favicon/articles.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("全部條目",None)])}
      <h1>📚 全部條目</h1>
      <div class="az-list">{rows}</div></main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(ARTICLES_OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_index():
    pre = ""
    W, H = 920, 420
    cx, cy, R = W/2, H/2, 168
    nodes = []
    for i, c in enumerate(C.CATEGORIES):
        ang = -math.pi/2 + i*2*math.pi/len(C.CATEGORIES)
        nodes.append((cx + R*math.cos(ang), cy + R*math.sin(ang), c))
    links = "".join(f'<line class="link" x1="{cx}" y1="{cy}" x2="{x:.0f}" y2="{y:.0f}"/>' for x,y,_ in nodes)
    dots = "".join(
        f'<g class="node"><circle cx="{x:.0f}" cy="{y:.0f}" r="{max(26, min(44, len(by_cat[c["id"]])*1.4)):.0f}"/>'
        f'<text x="{x:.0f}" y="{y+4:.0f}" text-anchor="middle">{e(c["name"][:5])}</text></g>'
        for x,y,c in nodes)
    center = f'<g class="node"><circle cx="{cx:.0f}" cy="{cy:.0f}" r="50" fill="#6b4a24"/><text x="{cx:.0f}" y="{cy+4:.0f}" text-anchor="middle" fill="#fff">沉香</text></g>'
    graph = f'<svg viewBox="0 0 {W} {H}" role="img" aria-label="知識圖譜">{links}{center}{dots}</svg>'
    cat_cards = "".join(
        f'<a class="card cat-card" href="category/{c["slug"]}.html" data-reveal data-delay="{i % 3}">'
        f'<div class="cat-img"><img src="{cat_img(c)}" alt="{e(c["name"])}" loading="lazy"></div>'
        f'<div class="c-body"><div class="c-kicker">分類 CH.{e(str(C.CATEGORIES.index(c)+1).zfill(2))}</div>'
        f'<div class="c-title">{e(c["name"])}</div></div></a>'
        for i, c in enumerate(C.CATEGORIES))
    # 最新文章：有 date 的（時事文）優先，日期新→舊；同日依寫作順序（穩定排序）
    dated = sorted([a for a in articles if a.get("date")], key=lambda a: a["date"], reverse=True)
    rest = sorted([a for a in articles if not a.get("date")], key=lambda a: a["slug"], reverse=True)
    latest = (dated + rest)[:10]
    latest_html = "".join(
        f'<a class="lg-card" href="articles/{a["slug"]}.html" data-reveal data-delay="{i % 3}">'
        + art_thumb(a)
        + f'<div class="c-cat">{e(a["catName"])}'
        + (f' · {e(a["date"])}' if a.get("date") else "")
        + f'</div><div class="c-title">{e(a["t"])}</div><div class="c-sum">{e(a["s"][:72])}…</div>'
        f'<span class="car-more">閱讀全文 →</span></a>' for i, a in enumerate(latest))
    tag_cnt = Counter(t for a in articles for t in a["tags"])
    rot_words = [{"q": t} for t, _ in tag_cnt.most_common(8)]
    rot_json = json.dumps(rot_words, ensure_ascii=False).replace("'", "&#39;")
    rot_first = rot_words[0]["q"] if rot_words else "沉香"
    from urllib.parse import quote as _q
    schema = [{"@type": "WebSite", "name": SITE["full"], "alternateName": [SITE["name"], SITE["brand"]],
               "slogan": SITE["slogan"], "description": SITE["desc"],
               "url": SITE["url"],
               "potentialAction": {"@type": "SearchAction",
                 "target": SITE["url"] + "/search.html?q={search_term_string}",
                 "query-input": "required name=search_term_string"}},
              {"@type": "Organization", "name": SITE["full"], "alternateName": SITE["brand"],
               "slogan": SITE["slogan"], "url": SITE["url"],
               "logo": SITE["url"] + "/assets/og/og-agarwood-home.jpg"}]
    h = head("首頁", SITE["desc"], pre, "", schema,
             og_image="assets/og/og-agarwood-home.jpg", favicon="assets/favicon/home.svg") + header_html(pre)
    extra_head = (f'<link rel="preload" as="image" href="assets/img/hero-agarwood-tree-full.webp" fetchpriority="high">'
                  f'<link rel="stylesheet" href="assets/css/home.css?v={VER}">')
    h = h.replace('</head>', extra_head + '</head>')
    h += f"""<section class="hero-full" aria-label="{e(SITE['name'])}">
      <div class="hero-full-bg" style="background-image:url('assets/img/hero-agarwood-tree-full.webp')"></div>
      <div class="hero-full-shade"></div>
      <div class="smoke" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
      <div class="hero-full-inner">
        <div class="hero-kicker">世界最齊全最詳細的沉香分類</div>
        <h1>Oudzoo 沉香知識百科</h1>
        <p class="lead">從樹脂到香韻——本站以「世界最齊全最詳細的分類」為目標，系統整理沉香基礎、植物樹種、結香形成、
        產區品系、品級品質、香品形式、品香香道、鑑賞辨偽、產業市場、法規保育、歷史文化與時事趨勢。</p>
        <div class="hero-rotator"><span class="dot-live" aria-hidden="true"></span>
          <span class="rot-label">此刻最多人查</span>
          <a id="rotWord" href="search.html?q={_q(rot_first)}" data-words='{rot_json}'>{e(rot_first)}</a></div>
        <div class="hero-actions"><a class="btn" href="#latest">閱讀最新文章</a>
          <a class="btn ghost" href="category/index.html">全部分類</a>
          <a class="btn ghost" href="search.html">進階搜尋</a></div>
      </div>
    </section>
    <div class="layout layout--home">
    {sidebar_html(pre)}
    <main>
      <div class="sec-head home-latest-head">
        <h2 id="latest">Oudzoo 最新文章</h2>
        <a class="latest-more" href="articles/index.html">看全部文章 →</a>
      </div>
      <div class="latest-grid">{latest_html}</div>
      <h2 id="cats" data-reveal>{len(C.CATEGORIES)} 大分類總覽</h2>
      <div class="cat-grid">{cat_cards}</div>
      <p class="fig-note">分類卡照片取自 Wikimedia Commons（CC0／公眾領域／CC BY／CC BY-SA），作者與授權詳見 <a href="credits.html">圖片授權與來源</a>。</p>
      <section class="daily" id="dailyBox" data-reveal>
        <div class="d-kicker">今日一香 · 隨機推薦</div>
        <h3 id="dailyTitle">在沉香知識百科裡，隨機挑一篇開始讀</h3>
        <p id="dailySum">按「換一篇」會從全站文章隨機抽一篇；每一篇都是完整章節，不是摘要。</p>
        <div class="d-actions"><a class="btn" id="dailyLink" href="articles/index.html">看全部文章 →</a>
          <button class="btn ghost" id="dailyShuffle" type="button">換一篇</button></div>
      </section>
      {knowledge_table()}
      <p style="margin-top:24px"><a class="btn" href="search.html">進階搜尋／多面向篩選</a>
         &nbsp;<a class="btn ghost" href="az.html">A–Z 索引</a>
         &nbsp;<a class="btn ghost" href="favorites.html">我的收藏</a>
         &nbsp;<a class="btn ghost" href="category/index.html">全部分類</a></p>
    </main></div>"""
    h += site_footer(pre) + fab_html(pre) + f'<script src="assets/js/home.js?v={VER}" defer></script>' + scripts(pre)
    with open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_az():
    pre = ""
    groups = defaultdict(list)
    for a in articles:
        groups[a["t"][0]].append(a)
    body = ""
    for k in sorted(groups.keys()):
        items = "".join(f'<a href="articles/{a["slug"]}.html">{e(a["t"])} <small style="color:var(--text-soft)">（{e(a["catName"])}）</small></a>' for a in sorted(groups[k], key=lambda x:x["t"]))
        body += f'<section class="az-group"><div class="az-letter">{e(k)}</div>{items}</section>'
    schema = breadcrumb_schema(pre, [("A–Z 索引", None)], None)
    h = head("A–Z 索引", f"沉香知識百科條目 A–Z 索引：{len(articles)} 篇條目依首字排序並標示分類與子主題，適合已知關鍵詞、想快速跳轉特定沉香條目時使用。",
             pre, "az.html", schema,
             og_image="assets/og/og-agarwood-az.jpg", favicon="assets/favicon/az.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("A–Z 索引",None)])}
      <h1>🔤 條目索引</h1><div class="az-index">{body}</div></main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(ROOT, "az.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_tags():
    pre = "../"
    cnt = Counter(t for a in articles for t in a["tags"])
    cloud = "".join(f'<a class="pill tag" href="{pre}search.html?q={e(t)}">{e(t)} ({n})</a>'
                    for t, n in cnt.most_common())
    schema = breadcrumb_schema(pre, [("標籤", None)], None)
    h = head("標籤總覽", "以標籤跨分類瀏覽沉香條目：奇楠、沉水、惠安系、星洲系、產區、辨偽、香道等 30 多組熱門主題一次串起，適合依興趣主題延伸閱讀。",
             pre, "tags/index.html", schema,
             og_image="assets/og/og-agarwood-tags.jpg", favicon="assets/favicon/tags.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("標籤",None)])}
      <h1>🏷️ 標籤系統</h1><div class="tag-cloud">{cloud}</div></main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(TAGS_OUT, "index.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_search():
    pre = ""
    cat_opts = "".join(f'<label><input type="checkbox" data-cat value="{c["id"]}"> {e(c["name"])}</label>' for c in C.CATEGORIES)
    grp_set = []
    for a in articles:
        if a["grp"] not in grp_set: grp_set.append(a["grp"])
    grp_opts = "".join(f'<label><input type="checkbox" data-grp value="{e(g)}"> {e(g)}</label>' for g in grp_set)
    schema = breadcrumb_schema(pre, [("搜尋", None)], None)
    h = head("進階搜尋", "沉香知識進階搜尋：關鍵字可加空白同時比對多組詞，並可依 11 大分類與子主題交叉篩選，快速找到產區、品級、香品或辨偽相關條目。",
             pre, "search.html", schema,
             og_image="assets/og/og-agarwood-search.jpg", favicon="assets/favicon/search.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("搜尋",None)])}
      <h1>🔍 進階搜尋</h1>
      <div class="facet-bar facet">
        <input id="q-input" type="search" placeholder="輸入關鍵字、產區或標籤…"
               style="flex:1;min-width:200px;padding:9px 12px;border-radius:8px;border:1px solid var(--border);background:var(--bg);color:var(--text)">
        <fieldset><legend>分類</legend>{cat_opts}</fieldset>
        <fieldset><legend>子主題</legend>{grp_opts}</fieldset>
      </div>
      <p>找到 <b id="result-count">0</b> 篇</p>
      <div class="card-grid" id="search-results"></div>
      </main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(ROOT, "search.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_favorites():
    pre = ""
    schema = breadcrumb_schema(pre, [("我的收藏", None)], None)
    h = head("我的收藏清單", "收藏想讀的沉香條目，清單只儲存在此瀏覽器本機、不需登入也不上傳伺服器；想比較的條目先收藏，之後再回來細讀，可隨時取消或一次清空。",
             pre, "favorites.html", schema,
             og_image="assets/og/og-agarwood-favorites.jpg", favicon="assets/favicon/favorites.svg") + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("我的收藏",None)])}
      <h1>⭐ 我的收藏清單</h1>
      <p class="lead">點擊條目上的「☆」即可收藏，收藏會儲存在此瀏覽器的本機端。</p>
      <div class="card-grid" id="fav-results"><div class="empty">尚未收藏任何條目。</div></div>
      <p style="margin-top:16px"><button class="btn ghost" id="fav-clear">清空收藏</button></p>
      </main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(ROOT, "favorites.html"), "w", encoding="utf-8") as f:
        f.write(h)

def clean_artist(s):
    """清理 Commons extmetadata 的 artist 欄：取連結顯示名、去 HTML、entity、網址與重複字串。"""
    s = s or ""
    s = re.sub(r"<a[^>]*>(.*?)</a>", lambda m: m.group(1), s, flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"https?://\S+", " ", s)
    s = re.sub(r"//commons\.wikimedia\.org\S*", " ", s)
    s = re.sub(r"^\s*(vi|en|zh|ja|ko|fr|de):", "", s.strip())
    s = re.sub(r"\s{2,}", " ", s).strip(" ,;·-")
    n = len(s)
    if n > 6 and n % 2 == 0 and s[: n // 2] == s[n // 2:]:
        s = s[: n // 2]
    return s


def render_credits():
    """圖片授權與來源頁（CC BY / CC BY-SA 的姓名標示頁）。"""
    pre = ""
    try:
        stocks = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock_credits.json"), encoding="utf-8"))
    except Exception:
        stocks = []
    try:
        cats = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cat_credits.json"), encoding="utf-8"))
    except Exception:
        cats = []
    try:
        figs = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stock2_credits.json"), encoding="utf-8"))
    except Exception:
        figs = []
    try:
        gen = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gen_credits.json"), encoding="utf-8"))
    except Exception:
        gen = []
    rows = []
    for c in cats:
        rows.append((c.get("file", ""), c.get("caption", ""), c.get("title", ""), c.get("artist", ""), c.get("license", ""), c.get("source", "")))
    for c in figs:
        rows.append((c.get("file", ""), c.get("caption", ""), c.get("title", ""), c.get("artist", ""), c.get("license", ""), c.get("source", "")))
    for c in gen:
        rows.append((c.get("file", ""), c.get("caption", ""), c.get("title", ""), c.get("artist", ""), c.get("license", ""), c.get("source", "")))
    for c in stocks:
        rows.append((c.get("file", ""), c.get("caption", ""), c.get("title", ""), c.get("artist", ""), c.get("license", ""), c.get("source", "")))
    trs = "".join(
        f"<tr><td><a href=\"{e(src)}\" target=\"_blank\" rel=\"noopener nofollow\">{e(title)}</a></td>"
        f"<td>{e(clean_artist(art))}</td><td>{e(lic)}</td><td>{e(cap)}</td></tr>"
        for _f, cap, title, art, lic, src in rows)
    schema = breadcrumb_schema(pre, [("圖片授權", None)], None)
    lic_cnt = {}
    for _f, _cap, _t, _a, _l, _s in rows:
        k = "CC0" if (_l or "").startswith("CC0") else ("公眾領域" if "Public" in (_l or "") else "CC BY／CC BY-SA")
        lic_cnt[k] = lic_cnt.get(k, 0) + 1
    stat = "、".join(f"{k} {v} 張" for k, v in sorted(lic_cnt.items(), key=lambda kv: -kv[1]))
    h = head("圖片授權與來源", "本站使用的照片來源、作者與授權標示，全部取自 Wikimedia Commons 的可商用授權（CC0、公眾領域、CC BY、CC BY-SA）。", pre, "credits.html", schema) + header_html(pre)
    h += f"""<div class="layout" style="grid-template-columns:1fr">
      <main class="page-card">{breadcrumb(pre,[("圖片授權",None)])}
      <h1>圖片授權與來源</h1>
      <p class="lead">本站照片取自 Wikimedia Commons 與 iNaturalist，僅採用可商用的授權：CC0、公眾領域（Public domain）、CC BY 與 CC BY-SA。文章配圖依各篇主題逐張挑選（樹種、產區現地、博物館標本、拍賣、香道器具、加工與市場），每張圖均標示原始檔名、作者、授權與本站用途；分類卡圖經過等比裁切，依原授權釋出。若你也想使用這些照片，請依下表回到原始頁面確認授權條款。</p>
      <div class="card" style="padding:16px 18px;margin:18px 0 6px;background:var(--sub);border:1px solid var(--line);border-radius:12px">
        <p style="margin:0 0 8px"><b>授權與再利用須知</b>（本站目前共 {len(rows)} 張：{e(stat)}）</p>
        <ul style="margin:0;padding-left:20px;font-size:.9rem;line-height:1.85">
          <li><b>CC0／公眾領域</b>：可自由商業使用，無須標示；本站仍主動列出作者與來源。</li>
          <li><b>CC BY</b>：可商業使用與改作，須標示作者、授權名稱與連結，並註明是否修改。</li>
          <li><b>CC BY-SA</b>：同上，且改作後的作品須以相同授權釋出（姓名標示－相同方式分享）。</li>
          <li><b>本站的處理</b>：僅做等比裁切、縮放與轉檔（WebP），未加濾鏡、未合成、未加文字；此屬輕度修改，已於本頁與各文章圖說註明。</li>
          <li><b>本站產生的版本</b>：經裁切／縮放的圖片若原授權為 CC BY-SA，該版本同樣以原授權（CC BY-SA 3.0 或 4.0）提供，任何人可依相同條款再利用。</li>
          <li><b>排除項目</b>：本站不使用 NC（禁商業）或 ND（禁改作）授權的圖片。</li>
        </ul>
      </div>
      <table style="width:100%;border-collapse:collapse;font-size:.9rem">
        <thead><tr><th style="text-align:left;padding:8px;border-bottom:1px solid var(--line)">原始檔案頁面</th>
        <th style="text-align:left;padding:8px;border-bottom:1px solid var(--line)">作者</th>
        <th style="text-align:left;padding:8px;border-bottom:1px solid var(--line)">授權</th>
        <th style="text-align:left;padding:8px;border-bottom:1px solid var(--line)">本站用途</th></tr></thead>
        <tbody>{trs}</tbody>
      </table>
      <p style="margin-top:18px;font-size:.85rem;color:var(--text-soft)">本站文字内容為 Oudzoo 沉香知識百科整理，圖片權利歸原作者；如有標示錯誤，請來信更正。</p>
      </main></div>"""
    h += site_footer(pre) + fab_html(pre) + scripts(pre)
    with open(os.path.join(ROOT, "credits.html"), "w", encoding="utf-8") as f:
        f.write(h)

def render_sitemap():
    urls = [SITE["url"] + "/", SITE["url"] + "/az.html", SITE["url"] + "/search.html",
            SITE["url"] + "/favorites.html", SITE["url"] + "/tags/index.html",
            SITE["url"] + "/category/index.html", SITE["url"] + "/articles/index.html",
            SITE["url"] + "/blog/"]
    for c in C.CATEGORIES:
        urls.append(SITE["url"] + f"/category/{c['slug']}.html")
    for a in articles:
        urls.append(SITE["url"] + f"/articles/{a['slug']}.html")
    today = datetime.date.today().isoformat()
    body = "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod><changefreq>monthly</changefreq><priority>0.8</priority></url>\n" for u in urls)
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{body}</urlset>
"""
    with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)

def render_robots():
    robots = f"""User-agent: *
Allow: /
Sitemap: {SITE['url']}/sitemap.xml
"""
    with open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)

def render_favicon():
    svg = """<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='#1d1710'/><circle cx='32' cy='32' r='22' fill='none' stroke='#c9a35f' stroke-width='1.6'/><circle cx='32' cy='32' r='15' fill='none' stroke='#c9a35f' stroke-width='.8' opacity='.7'/><path d='M32 42 v-12' stroke='#e3c990' stroke-width='2' stroke-linecap='round'/><path d='M27 30 q-5 -3 -1 -7 M37 30 q5 -3 1 -7' stroke='#e3c990' stroke-width='1.6' fill='none' opacity='.9' stroke-linecap='round'/><circle cx='32' cy='15' r='2' fill='#e3c990'/></svg>"""
    with open(os.path.join(ROOT, "assets", "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(svg)

def dump_data():
    nav_tree = [dict(id=c["id"], name=c["name"], slug=c["slug"], icon=c["icon"], desc=c["desc"],
                     groups=[dict(id=gid, name=C.GROUPS.get(gid, gid),
                                  children=[dict(slug=a["slug"], title=a["t"], wip=bool(a.get("wip"))) for a in arts])
                             for gid, arts in cat_groups(c["id"])])
                for c in C.CATEGORIES]
    flat = [dict(slug=a["slug"], title=a["t"], cat=a["c"], catName=a["catName"], grp=a["grp"],
                 tags=a["tags"], origin=a.get("origin",""), s=a["s"], wip=bool(a.get("wip"))) for a in articles]
    with open(os.path.join(DATA_OUT, "nav_tree.json"), "w", encoding="utf-8") as f:
        json.dump(nav_tree, f, ensure_ascii=False, indent=2)
    with open(os.path.join(DATA_OUT, "articles.json"), "w", encoding="utf-8") as f:
        json.dump(flat, f, ensure_ascii=False, indent=2)
    with open(os.path.join(ASSETS_JS, "site-data.js"), "w", encoding="utf-8") as f:
        f.write("// 自動產生，勿手改\nwindow.SITE_DATA = " +
                json.dumps({"navTree": nav_tree, "articles": flat}, ensure_ascii=False) + ";\n")

def collect_urls():
    """與 render_sitemap() 相同的 URL 清單，供 SEO 推送使用。"""
    urls = [SITE["url"] + "/", SITE["url"] + "/az.html", SITE["url"] + "/search.html",
            SITE["url"] + "/favorites.html", SITE["url"] + "/tags/index.html",
            SITE["url"] + "/category/index.html", SITE["url"] + "/articles/index.html",
            SITE["url"] + "/blog/"]
    for c in C.CATEGORIES:
        urls.append(SITE["url"] + f"/category/{c['slug']}.html")
    for a in articles:
        urls.append(SITE["url"] + f"/articles/{a['slug']}.html")
    return urls

def main():
    dump_data()
    render_favicon()
    render_index(); render_az(); render_tags(); render_search(); render_favorites(); render_credits()
    render_sitemap(); render_robots()
    render_category_index(); render_articles_index(); render_blog()
    for c in C.CATEGORIES: render_category(c)
    for a in articles: render_article(a)
    # SEO 主動推送：IndexNow（Bing/Yandex/Naver/Seznam）＋ 百度主動推送
    try:
        from push_seo import maybe_push
        maybe_push(collect_urls(), ROOT)
    except Exception as ex:
        print(f"[SEO推送] 略過（不影響建置）：{ex}")
    print(f"完成：{len(articles)} 條目頁 + {len(C.CATEGORIES)} 分類頁(含分頁) + 分類/條目索引 + BLOG + 首頁/A-Z/標籤/搜尋/收藏/地圖")

if __name__ == "__main__":
    main()
