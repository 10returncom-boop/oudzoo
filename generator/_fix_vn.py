import io
p = "build.py"
s = io.open(p, encoding="utf-8").read()
old = ('"vietnam-agarwood": "vn-museum", "nha-trang": "nhatrang-tower",\n'
       '    "fusen-red-soil": "vn-wood", "hue-agarwood": "vn-lot-a",\n'
       '    "quang-binh": "vn-lot-b", "khang-hoa": "vn-museum",')
new = ('"vietnam-agarwood": "vn-wood", "nha-trang": "vn-lot-a",\n'
       '    "fusen-red-soil": "museum-lot", "hue-agarwood": "vn-lot-b",\n'
       '    "quang-binh": "nhatrang-tower", "khang-hoa": "vn-museum",')
assert old in s
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("ok")
