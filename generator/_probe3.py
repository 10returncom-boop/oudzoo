import sys, re
sys.path.insert(0,".")
import content_data as C
def plain(a):
    parts=[a.get("s","")]
    for s in a.get("secs") or []:
        parts += s.get("paras",[])
        for sub in s.get("subs") or []: parts += sub.get("paras",[])
    return "".join(parts)
rows=[]
for a in C.A:
    rows.append((len(re.sub(r"\s","",plain(a))), a["c"], a["slug"]))
import collections
per = collections.Counter(r[1] for r in rows)
print("每分類篇數:", dict(per))
print("目前最長:", max(rows))
print("\n各分類 slugs:")
for c in C.CATEGORIES:
    subs=[r[2] for r in rows if r[1]==c["id"]]
    print(f'\n{c["name"]} ({len(subs)}): ' + ", ".join(subs))
