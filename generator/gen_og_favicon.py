# -*- coding: utf-8 -*-
"""gen_og_favicon.py — 產生各資料夾／分類頁專屬 OG 圖（1200×630）與 favicon。
執行：python gen_og_favicon.py
輸出：assets/og/og_*.jpg、assets/favicon/*.svg
字型：Noto Serif TC / Noto Sans TC（完整支援繁簡，避免缺字方框）
"""
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import content_data as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(ROOT, "assets", "img")
OGD = os.path.join(ROOT, "assets", "og")
FAVD = os.path.join(ROOT, "assets", "favicon")
os.makedirs(OGD, exist_ok=True)
os.makedirs(FAVD, exist_ok=True)

FONT_DIR = r"C:\Windows\Fonts"
SERIF = os.path.join(FONT_DIR, "NotoSerifTC-VF.ttf")
SANS = os.path.join(FONT_DIR, "NotoSansTC-VF.ttf")

GOLD = (230, 205, 146)
GOLD_D = (201, 163, 95)
CREAM = (246, 238, 224)

W, H = 1200, 630


def font(path, size, weight=None):
    f = ImageFont.truetype(path, size)
    if weight:
        for name in (weight, "Bold", "SemiBold", "Medium"):
            try:
                f.set_variation_by_name(name)
                return f
            except Exception:
                continue
        try:
            f.set_variation_by_axes([700 if weight in ("Bold", "Black") else 500])
        except Exception:
            pass
    return f


def cover(im, w, h):
    r = max(w / im.width, h / im.height)
    im = im.resize((max(w, int(im.width * r + 0.5)), max(h, int(im.height * r + 0.5))), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def gradient(w, h):
    """左深右淺的橫向漸層遮罩，讓文字區域夠暗、右側保留照片細節。"""
    g = Image.new("L", (w, 1))
    px = g.load()
    for x in range(w):
        t = x / (w - 1)
        # 0.93 → 0.22，前 45% 維持較深
        v = 0.93 - 0.71 * (t ** 0.85)
        px[x, 0] = int(255 * v)
    return g.resize((w, h))


def wrap(draw, text, fnt, max_w):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        trial = cur + ch
        if draw.textlength(trial, font=fnt) > max_w and cur:
            lines.append(cur); cur = ch
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def brand_mark(d, cx, cy, r=24):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD_D, width=2)
    d.ellipse([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], outline=(201, 163, 95, 150), width=1)
    d.line([cx, cy + 10, cx, cy - 10], fill=GOLD, width=2)
    d.arc([cx - 12, cy - 16, cx - 2, cy - 4], 200, 340, fill=GOLD, width=2)
    d.arc([cx + 2, cy - 16, cx + 12, cy - 4], 200, 340, fill=GOLD, width=2)
    d.ellipse([cx - 2, cy - r + 5, cx + 2, cy - r + 9], fill=GOLD)


def make_og(fname, kicker, title, desc, base, color="#c9a35f"):
    base_path = os.path.join(IMG, base) if base else ""
    if base and os.path.exists(base_path):
        im = Image.open(base_path).convert("RGB")
        canvas = cover(im, W, H)
    else:
        canvas = Image.new("RGB", (W, H), (28, 21, 13))

    # 深色底＋左側漸層
    shade = Image.new("RGBA", (W, H), (18, 12, 6, 255))
    shade.putalpha(gradient(W, H))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), shade)

    # 底部緞帶
    band = Image.new("RGBA", (W, 96), (14, 10, 5, 190))
    canvas.alpha_composite(band, (0, H - 96))

    d = ImageDraw.Draw(canvas)

    # 金色細框
    d.rectangle([28, 28, W - 29, H - 29], outline=(201, 163, 95, 90), width=1)

    # 左上品牌
    brand_mark(d, 74, 84, 22)
    fb = font(SANS, 24, "Medium")
    d.text((112, 70), "OUDZOO", font=fb, fill=GOLD)
    fs = font(SANS, 17)
    d.text((112, 100), "世界沉香知識百科 · AGARWOOD ENCYCLOPEDIA", font=fs, fill=(214, 196, 166))

    # kicker
    fk = font(SANS, 22, "Medium")
    d.text((72, 176), kicker, font=fk, fill=GOLD)

    # 標題（最多兩行）
    ft = font(SERIF, 78, "Bold")
    lines = wrap(d, title, ft, 940)
    if len(lines) > 2:
        ft = font(SERIF, 64, "Bold")
        lines = wrap(d, title, ft, 940)[:3]
    y = 224
    for ln in lines[:2]:
        f_line = ft
        if ln.strip() and all(ord(ch) > 0x2E80 for ch in ln.strip()):
            f_line = font(SERIF, 104, "Bold")   # 純中文行放大，與拉丁大字等量齊觀
        d.text((70, y), ln, font=f_line, fill=CREAM)
        y += int(f_line.size * 1.30)

    # 分隔線
    d.line([72, y + 12, 232, y + 12], fill=color, width=3)
    y += 44

    # 描述
    fd = font(SANS, 26)
    for ln in wrap(d, desc, fd, 780)[:3]:
        d.text((72, y), ln, font=fd, fill=(226, 214, 194))
        y += 42

    # 右下網域
    fu = font(SANS, 24, "Medium")
    d.text((W - 60 - d.textlength("oudzoo.com", font=fu), H - 74), "oudzoo.com", font=fu, fill=GOLD)

    canvas.convert("RGB").save(os.path.join(OGD, fname), "JPEG", quality=90, optimize=True, progressive=True)
    return fname


# ===== favicon =====
ICON_PATHS = {
    "overview": '<path d="M12 3 C18 8 18 15 12 21 C6 15 6 8 12 3z"/>',
    "botany": '<path d="M12 4 L8 9 M12 4 L16 9 M12 4 v12 M9 21 h6"/>',
    "formation": '<path d="M12 4 L4 9 h16 z M12 9 L5 14 h14 z M12 14 L6 20 h12 z"/>',
    "origin": '<circle cx="12" cy="12" r="8"/><path d="M4 12 h16 M12 4 c3 3 3 13 0 16 M12 4 c-3 3-3 13 0 16"/>',
    "quality": '<path d="M6 5 h12 l3 6 -9 9 -9 -9z M4 11 h16"/>',
    "form": '<path d="M12 20 V8 M8 8 h8 M12 8 c-1-1-2-2-1-4 M13 8 c1-1 2-2 1-4"/>',
    "way": '<path d="M5 10 h14 v5 a2 2 0 0 1-2 2 H7 a2 2 0 0 1-2-2z M8 6 h8 M9 6 v4 M15 6 v4"/>',
    "appraisal": '<path d="M2.5 12 c4.5-6.5 14.5-6.5 19 0 c-4.5 6.5-14.5 6.5-19 0z"/><circle cx="12" cy="12" r="3.2"/>',
    "industry": '<path d="M3 18 L9 12 L13 15 L21 7 M21 7 h-4 M21 7 v4"/>',
    "law": '<path d="M12 3 l7 3 v6 c0 5-3 8-7 9-4-1-7-4-7-9 V6z"/>',
    "culture": '<path d="M12 6 c-2-2-6-2-8 0 v12 c2-2 6-2 8 0 c2-2 6-2 8 0 V6 c-2-2-6-2-8 0z"/>',
    "news": '<rect x="5" y="5" width="14" height="14" rx="2"/><path d="M8 9 h5 M8 12.4 h5 M8 15.8 h5 M16 9 h1.5 M16 12.4 h1.5 M16 15.8 h1.5"/>',
    # 區塊用
    "articles": '<path d="M6 4 h9 l4 4 v12 H6z M15 4 v4 h4"/><path d="M9 12 h6 M9 16 h6"/>',
    "category": '<path d="M4 4 h7 v7 H4z M13 4 h7 v7 h-7z M4 13 h7 v7 H4z M13 13 h7 v7 h-7z"/>',
    "tags": '<path d="M4 11 L11 4 h8 v8 L12 19z"/><circle cx="15" cy="8" r="1.4"/>',
    "search": '<circle cx="10.5" cy="10.5" r="6"/><path d="M15 15 L21 21"/>',
    "favorites": '<path d="M12 4 l2.5 5.2 5.7.8 -4.1 4 1 5.7 -5.1-2.7 -5.1 2.7 1-5.7 -4.1-4 5.7-.8z"/>',
    "home": '<path d="M4 11 L12 4 L20 11 V20 h-6 v-5 h-4 v5 H4z"/>',
    "shop": '<path d="M4 7 h16 l-1.4 12 H5.4z"/><path d="M9 7 V6 a3 3 0 0 1 6 0 v1"/>',
    "admin": '<circle cx="12" cy="12" r="3"/><path d="M12 3 v3 M12 18 v3 M3 12 h3 M18 12 h3 M5.6 5.6 l2.1 2.1 M16.3 16.3 l2.1 2.1 M18.4 5.6 l-2.1 2.1 M7.7 16.3 l-2.1 2.1"/>',
    "404": '<circle cx="12" cy="12" r="8"/><path d="M6.4 17.6 L17.6 6.4"/>',
    "az": '<path d="M4 6 h8 M4 12 h6 M4 18 h4"/><path d="M17 5 v14 M14 16 l3 3 3-3"/>',
}

BLOCK_COLORS = {
    "home": "#c9a35f", "articles": "#b98f52", "category": "#a47e3f", "tags": "#7f8f5f",
    "search": "#5f7f8f", "favorites": "#c0a05a", "shop": "#1f5d47", "admin": "#9fb4d6", "404": "#6b4a24",
    "az": "#9a7b4f",
}
CAT_COLORS = {
    "overview": "#7a9b57", "botany": "#5f8d4e", "formation": "#b07a3c", "origin": "#3f7fa6",
    "quality": "#c9a35f", "form": "#a8743f", "way": "#c47b3e", "appraisal": "#8b6bb1",
    "industry": "#4f8a6b", "law": "#6b7fa6", "culture": "#a4523f", "news": "#c2762a",
}

# 分類 slug → 分類卡圖檔名（3seo）
CAT_IMG_REF = {
    "overview": "category-agarwood-basics", "botany": "category-agarwood-tree-species",
    "formation": "category-agarwood-resin-formation", "origin": "category-agarwood-origin-regions",
    "quality": "category-agarwood-grade-quality", "form": "category-agarwood-product-forms",
    "way": "category-agarwood-incense-ceremony", "appraisal": "category-agarwood-appraisal-fake",
    "industry": "category-agarwood-market-trade", "law": "category-agarwood-cites-law",
    "culture": "category-agarwood-history-culture", "news": "category-agarwood-news-trend",
}


def make_favicon(fname, icon_key, color):
    body = ICON_PATHS.get(icon_key, ICON_PATHS["overview"])
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img" aria-label="沉香百科">
  <rect width="64" height="64" rx="15" fill="#1d1710"/>
  <rect x="1.2" y="1.2" width="61.6" height="61.6" rx="14" fill="none" stroke="{color}" stroke-width="1" opacity=".55"/>
  <circle cx="32" cy="32" r="26" fill="none" stroke="{color}" stroke-width="1" opacity=".35"/>
  <g transform="translate(16,16)" fill="none" stroke="{color}" stroke-width="1.7"
     stroke-linecap="round" stroke-linejoin="round" opacity=".95">{body}</g>
</svg>"""
    with open(os.path.join(FAVD, fname), "w", encoding="utf-8") as f:
        f.write(svg)


def make_app_icons():
    """apple-touch-icon（180）＋ favicon.ico（16/32/48），造型對齊 SVG favicon：深底、金雙環、香爐香煙。"""
    S = 180
    im = Image.new("RGB", (S, S), "#1d1710")
    d = ImageDraw.Draw(im)
    k = S / 64.0

    def P(v):
        return v * k

    # 外框（圓角，iOS 會再自己裁圓）
    d.rounded_rectangle([P(1.2), P(1.2), P(62.8), P(62.8)], radius=P(14),
                        outline=GOLD_D, width=max(2, round(P(1.1))))
    # 金雙環
    d.ellipse([P(6), P(6), P(58), P(58)], outline=GOLD_D, width=max(3, round(P(1.7))))
    d.ellipse([P(11.5), P(11.5), P(52.5), P(52.5)], outline=(201, 163, 95), width=max(1, round(P(0.8))))
    # 香柱
    d.line([P(32), P(45), P(32), P(27)], fill=GOLD, width=max(3, round(P(2.0))))
    # 香灰頂
    d.ellipse([P(30.2), P(23.4), P(33.8), P(27.0)], fill=GOLD)
    # 兩道香煙
    d.arc([P(19), P(11), P(30.5), P(25)], 200, 338, fill=GOLD, width=max(2, round(P(1.5))))
    d.arc([P(33.5), P(11), P(45), P(25)], 202, 340, fill=GOLD, width=max(2, round(P(1.5))))
    im.save(os.path.join(FAVD, "apple-touch-icon.png"), "PNG")
    im.resize((512, 512), Image.LANCZOS).save(os.path.join(FAVD, "icon-512.png"), "PNG")
    im.save(os.path.join(FAVD, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)])
    return ["apple-touch-icon.png", "icon-512.png", "favicon.ico"]


def main():
    made = []
    made += make_app_icons()
    # 首頁
    made.append(make_og("og-agarwood-home.jpg", "世界沉香知識百科 · 最神秘的味道 · 151 篇",
                        "OUDZOO\n沉香", "世上最貴的木頭，也是最神秘的味道。",
                        "hero-agarwood-forest.webp", BLOCK_COLORS["home"]))
    make_favicon("home.svg", "home", BLOCK_COLORS["home"])
    # 分類（含時事與趨勢）
    for i, c in enumerate(C.CATEGORIES):
        made.append(make_og(
            f"og-agarwood-category-{c['slug']}.jpg",
            f"分類 CH.{str(i+1).zfill(2)} · AGARWOOD",
            c["name"],
            c["desc"],
            CAT_IMG_REF.get(c["slug"], "category-agarwood-basics") + ".webp",
            CAT_COLORS.get(c["slug"], "#c9a35f"),
        ))
        make_favicon(f"cat_{c['slug']}.svg", c["slug"], CAT_COLORS.get(c["slug"], "#c9a35f"))

    # 資料夾／區塊頁
    blocks = [
        ("articles", "全部條目 · A–Z", "全部條目", "全站沉香知識條目 A–Z 一覽，依分類與子主題快速跳轉。", "category-agarwood-basics.webp"),
        ("category", "分類總覽 · 12 大類", "全部分類", "沉香基礎、樹種、結香、產區、品級、香品、香道、辨偽、市場、法規、文化與時事。", "hero-agarwood-forest.webp"),
        ("tags", "標籤系統 · 跨分類", "標籤總覽", "以標籤跨分類瀏覽沉香條目，從奇楠、沉水到惠安系一次串起。", "category-agarwood-grade-quality.webp"),
        ("search", "進階搜尋 · 多面向", "搜尋沉香知識", "關鍵字＋分類＋子主題多面向篩選，支援多關鍵字同時比對。", "category-agarwood-appraisal-fake.webp"),
        ("az", "A–Z 索引 · 全站條目", "條目索引", "依首字 A–Z 排列全站沉香條目，標示分類與子主題，快速定位。", "category-agarwood-basics.webp"),
        ("favorites", "本機收藏 · 免登入", "我的收藏清單", "一鍵收藏想讀的沉香條目，清單存在此瀏覽器，不經伺服器。", "category-agarwood-product-forms.webp"),
        ("shop", "沉香專門 · 線上選物", "Oudzoo 沉香專門", "沉香商品分類、購物車、詢價單與訂單查詢，一次在同一頁完成。", "category-agarwood-product-forms.webp"),
        ("admin", "營運後台 · 僅供管理", "商店後台管理", "訂單查詢、金流開關、物流出貨、逾期清理與 CSV 對帳匯出。", None),
        ("404", "找不到頁面 · 404", "這條香路沒有盡頭", "網址不存在、已移動或已下架，回首頁或用網站地圖重新找起。", "hero-agarwood-forest.webp"),
    ]
    for key, kicker, title, desc, base in blocks:
        made.append(make_og(f"og-agarwood-{key}.jpg", kicker, title, desc, base or "", BLOCK_COLORS.get(key, "#c9a35f")))
        make_favicon(f"{key}.svg", key, BLOCK_COLORS.get(key, "#c9a35f"))

    print(f"完成：{len(made)} 張 OG 圖 / {len(os.listdir(FAVD))} 個 favicon")


if __name__ == "__main__":
    main()
