import sys; sys.path.insert(0,".")
import content_data as C
tgt=["thymelaeaceae","aquilaria-genus","gyrinops-genus","aquilaria-malaccensis","aquilaria-crassna"]
for a in C.A:
    if a["slug"] in tgt:
        print(a["slug"],"|",a["t"])
        print("  s:",a.get("s","")[:150])
        print("  origin:",a.get("origin","")[:60])
        print()
print("GROUPS:", {k:v for k,v in list(C.GROUPS.items())[:8]})
