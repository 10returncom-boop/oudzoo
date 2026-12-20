import glob, io, re
abs_refs = {}
for f in glob.glob(r"D:\_____325WWW______21站\oudzoo.com\**\*.html", recursive=True):
    h = io.open(f, encoding="utf-8").read()
    for m in re.finditer(r'(?:src|href)="(/[^"/][^"]*)"', h):
        key = m.group(1)
        abs_refs.setdefault(key, []).append(f.split("oudzoo.com")[-1])
for k, v in sorted(abs_refs.items())[:40]:
    print(k, "->", len(v), "files", v[:2])
print("total distinct absolute refs:", len(abs_refs))
