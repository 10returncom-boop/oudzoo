import sys, re; sys.path.insert(0,".")
import bodies_botany2 as B
for k,v in B.SECS.items():
    n=len(re.sub(r"\s","","".join([s.get("h","") for s in v]+[p for s in v for p in s["paras"]])))
    print(f'{k:26s} {n:5d}字 {len(v)}節')
