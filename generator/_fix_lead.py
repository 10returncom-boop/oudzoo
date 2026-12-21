# -*- coding: utf-8 -*-
import io
p = r"D:\_____325WWW______21站\oudzoo.com\generator\build.py"
s = io.open(p, encoding="utf-8").read()
a = '("overview", "\u6982\u8ff0", '
b = '("overview", "", '
print("found", s.count(a))
s = s.replace(a, b)
old_toc = 'toc = "".join(f\'<li><a href="#{sid}">{e(title)}</a></li>\' for sid, title, _ in secs)'
new_toc = 'toc = "".join(f\'<li><a href="#{sid}">{e(title)}</a></li>\' for sid, title, _ in secs if title)'
print("toc", s.count(old_toc))
s = s.replace(old_toc, new_toc)
old_body = 'body = "".join(f\'<section id="{sid}"><h2>{e(title)}</h2>{content}</section>\' for sid, title, content in secs)'
new_body = 'body = "".join(f\'<section id="{sid}">\' + (f\'<h2>{e(title)}</h2>\' if title else "") + f\'{content}</section>\' for sid, title, content in secs)'
print("body", s.count(old_body))
s = s.replace(old_body, new_body)
io.open(p, "w", encoding="utf-8", newline="").write(s)
print("done")
