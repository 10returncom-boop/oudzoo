import io
p = "_mkstock2.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('"auction-hk": (("p1", 5)', '"auction-hk": (("p1", 6)')
s = s.replace('    "tw-soil": (("p3", 6), "台灣現地採出的沉香，外表仍帶土層與原木皮。"),\n', '')
s = s.replace('    "tw-soil2": (("p3", 7), "沉香原木與土石並置，可看出採集環境。"),\n', '')
io.open(p, "w", encoding="utf-8").write(s)
print("tw-soil" in s, "p1\", 6" in s)
