import sys, re; sys.path.insert(0,".")
import importlib, bodies_origin as B
importlib.reload(B)
tot=0
for k,v in B.SECS.items():
    n=len(re.sub(r"\s","","".join([s.get("h","") for s in v]+[p for s in v for p in s["paras"]])))
    tot+=n; print(f'{k:22s} {n:5d}字 {len(v)}節')
print("合計",tot)
