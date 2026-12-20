import sys, re; sys.path.insert(0,".")
import bodies_botany as B
tot=0
for k,v in B.SECS.items():
    n=len(re.sub(r"\s","","".join([s.get("h","") for s in v]+[p for s in v for p in s["paras"]]+[y.get("h","") for s in v for y in (s.get("subs") or [])]+[p for s in v for y in (s.get("subs") or []) for p in y["paras"]])))
    tot+=n
    flag="OK " if n>=1500 else " 少"
    print(f'{flag} {k:24s} {n:5d}字 {len(v)}節')
print("合計",tot)
