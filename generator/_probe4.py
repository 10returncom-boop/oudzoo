import sys, re
sys.path.insert(0,".")
import content_data as C
row=[]
for a in C.A:
    s=a.get("secs") or []
    n=len(re.sub(r"\s","","".join(("".join(x.get("paras",[]))+ "".join("".join(y.get("paras",[])) for y in x.get("subs",[]) or [])) for x in s)))
    if s: row.append((n, len(s), a["slug"]))
print("已有 secs 的篇數:", len(row))
for r in sorted(row): print(f"  {r[0]:5d}字 {r[1]}節  {r[2]}")
