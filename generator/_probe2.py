import sys, json
sys.path.insert(0,".")
import content_data as C
a = C.A[0]
print("keys:", list(a.keys()))
for k,v in a.items():
    s = repr(v)
    print(f"  {k}: {type(v).__name__} len={len(v) if hasattr(v,'__len__') else '-'} {s[:160]}")
