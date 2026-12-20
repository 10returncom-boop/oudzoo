import sys, io, json, re
sys.path.insert(0, ".")
import content_data as C
arts = C.A
print("total articles:", len(arts))
def body_len(a):
    n = 0
    for s in a.get("secs", []) or []:
        # 章節可能是 (id, title, html) 或 dict
        if isinstance(s, (list, tuple)) and len(s) >= 3:
            n += len(re.sub(r"<[^>]+>", "", str(s[2])))
        elif isinstance(s, dict):
            n += len(re.sub(r"<[^>]+>", "", str(s.get("html",""))))
    return n
rows = []
for a in arts:
    rows.append((body_len(a), len(a.get("secs", []) or []), a["slug"], a["t"][:28]))
rows.sort()
import collections
print("字數分布:", collections.Counter([("0-200" if r[0]<200 else "200-500" if r[0]<500 else "500-1000" if r[0]<1000 else "1000-1500" if r[0]<1500 else "1500+") for r in rows]))
print("\n最短 20 篇:")
for r in rows[:20]:
    print(f"  {r[0]:5d}字 {r[1]}節  {r[2]}  {r[3]}")
print("\n最長 5 篇:")
for r in rows[-5:]:
    print(f"  {r[0]:5d}字 {r[1]}節  {r[2]}  {r[3]}")
