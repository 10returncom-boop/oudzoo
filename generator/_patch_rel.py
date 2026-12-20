import io, re
p = r"D:\_____325WWW______21站\oudzoo.com\generator\build.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('def stock_figure(a):', 'def stock_figure(a, pre="../"):')
s = s.replace('<img src="{c["file"]}"', '<img src="{pre}{c["file"].lstrip("/")}"')
s = s.replace('_fig = stock_figure(a)', '_fig = stock_figure(a, pre)')
io.open(p, "w", encoding="utf-8").write(s)
print('ok', 'pre}{c["file"]' in s, 'stock_figure(a, pre)' in s)
