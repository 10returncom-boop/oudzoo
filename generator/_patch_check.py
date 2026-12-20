import io
p = r"D:\_____325WWW______21站\oudzoo.com\generator\_linkcheck.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace("""    u = urllib.parse.urljoin(page, href)
    if not u.startswith(BASE):
        return None
    return u""",
"""    u = urllib.parse.urljoin(page, href)
    if not u.startswith(BASE):
        return None
    sp = urllib.parse.urlsplit(u)
    q = urllib.parse.quote(sp.query, safe="=&%")
    path = urllib.parse.quote(urllib.parse.unquote(sp.path), safe="/%")
    return urllib.parse.urlunsplit((sp.scheme, sp.netloc, path, q, ""))""")
io.open(p, "w", encoding="utf-8").write(s)
print("patched", "urllib.parse.quote(sp.query" in s)
