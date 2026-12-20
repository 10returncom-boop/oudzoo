import sys, re, importlib
sys.path.insert(0,".")
import content_data as C
importlib.reload(C)
tgt=["what-is-agarwood","agarwood-not-wood","agarwood-vs-sandalwood","agarwood-name"]
for a in C.A:
    if a["slug"] in tgt:
        n=len(re.sub(r"\s","","".join(a.get("s","")+ "".join(x.get("paras",[]) + sum([y.get("paras",[]) for y in x.get("subs",[]) or []],[])) for x in a.get("secs",[]))))
        print(f'{a["slug"]:26s} {n:5d}字  {len(a.get("secs",[]))}節  wip={a["wip"]}')
