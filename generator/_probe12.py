import sys,re; sys.path.insert(0,".")
import bodies_overview2 as O, bodies_origin2 as R
def cnt(d):
    t=0
    for k,v in d.SECS.items():
        n=len(re.sub(r"\s","","".join([s.get("h","") for s in v]+[p for s in v for p in s["paras"]])));t+=n
    return t,len(d.SECS)
print("overview2",cnt(O)); print("origin2",cnt(R))
