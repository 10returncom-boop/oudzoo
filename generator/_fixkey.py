import io
p = r"D:\_____325WWW______21站\oudzoo.com\generator\bodies_deep_originA.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('_a("daraq",', '_a("daraq-agarwood",')
io.open(p, "w", encoding="utf-8").write(s)
print('ok', '_a("daraq-agarwood"' in s)
