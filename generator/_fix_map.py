import io
p = "build.py"
s = io.open(p, encoding="utf-8").read()
s = s.replace('"water-sink": "thin-slice2", "soil-sink": "tw-soil", "sand-sink": "tw-soil2"',
              '"water-sink": "thin-slice2", "soil-sink": "trunk-split", "sand-sink": "museum-lot"')
s = s.replace('"yunnan-agarwood": "leaves-plate", "taiwan-agarwood": "tw-soil"',
              '"yunnan-agarwood": "leaves-plate", "taiwan-agarwood": "sinensis-plate"')
s = s.replace('VER = "20261221A"', 'VER = "20261221B"')
io.open(p, "w", encoding="utf-8").write(s)
print("tw-soil" in s, "20261221B" in s)
