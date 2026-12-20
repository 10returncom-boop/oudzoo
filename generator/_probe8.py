import sys; sys.path.insert(0,".")
import content_data as C
tgt=["aquilaria-sinensis","aquilaria-filaria","aquilaria-hirta","aquilaria-beccariana","agarwood-species","tree-habitat","endangered-tree","agarwood-cultivation"]
for a in C.A:
    if a["slug"] in tgt:
        print(a["slug"],"|",a["t"])
