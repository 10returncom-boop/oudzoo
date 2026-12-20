import io
p = r"D:\_____325WWW______21站\oudzoo.com\generator\build.py"
s = io.open(p, encoding="utf-8").read()
old = """    foot = FOOTER_TEXT.replace('href="sitemap.xml"', f'href="{pre}sitemap.xml"')"""
new = """    foot = FOOTER_TEXT.replace('href="sitemap.xml"', f'href="{pre}sitemap.xml"')
    foot = foot.replace('網站地圖</a>', f'網站地圖</a> · <a href="{pre}credits.html">圖片授權與來源</a>')"""
assert old in s
s = s.replace(old, new)
s = s.replace("render_index(); render_az(); render_tags(); render_search(); render_favorites()",
              "render_index(); render_az(); render_tags(); render_search(); render_favorites(); render_credits()")
s = s.replace('VER = "20261220S"', 'VER = "20261221A"')
io.open(p, "w", encoding="utf-8").write(s)
print("ok", "render_credits()" in s, "20261221A" in s, "圖片授權與來源</a>" in s)
